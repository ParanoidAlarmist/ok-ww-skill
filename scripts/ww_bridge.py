#!/usr/bin/env python
"""
ww_bridge.py - ok-wuthering-waves 桥接脚本
通过 CLI 子命令管理游戏启动、任务配置、任务执行和状态监控。
仅依赖 stdlib + psutil。
"""

import argparse
import ctypes
import io
import json
import os
import subprocess
import sys
import time
from pathlib import Path

# 确保 stdout 使用 UTF-8 编码 (Windows 控制台默认非 UTF-8)
if sys.platform == 'win32':
    sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8', errors='replace')
    sys.stderr = io.TextIOWrapper(sys.stderr.buffer, encoding='utf-8', errors='replace')

try:
    import psutil
except ImportError:
    print(json.dumps({"error": "psutil not installed. Run: pip install psutil"}))
    sys.exit(1)

# ─── 配置加载 ──────────────────────────────────────────────────────────────────

SKILL_DIR = Path(__file__).resolve().parent.parent  # skill/
CONFIG_FILE = SKILL_DIR / 'config.json'
CONFIG_EXAMPLE = SKILL_DIR / 'config.example.json'


def _load_config():
    """从 config.json 或环境变量加载配置，返回 (okww_dir, python)."""
    config = {}
    if CONFIG_FILE.exists():
        try:
            with open(CONFIG_FILE, 'r', encoding='utf-8') as f:
                config = json.load(f)
        except (json.JSONDecodeError, OSError) as e:
            print(json.dumps({
                "error": f"Failed to parse {CONFIG_FILE}: {e}",
                "hint": f"Check JSON syntax in {CONFIG_FILE}"
            }))
            sys.exit(1)

    # okww_dir: config.json > env > error
    okww_dir_str = config.get('okww_dir') or os.environ.get('OKWW_DIR')
    if not okww_dir_str:
        print(json.dumps({
            "error": "ok-ww project directory not configured",
            "hint": f"Copy {CONFIG_EXAMPLE} to {CONFIG_FILE} and fill in your paths"
        }))
        sys.exit(1)

    okww_dir = Path(okww_dir_str)
    if not (okww_dir / 'main.py').exists():
        print(json.dumps({
            "error": f"ok-wuthering-waves not found at: {okww_dir}",
            "hint": "Ensure okww_dir points to a valid ok-wuthering-waves project (should contain main.py)"
        }))
        sys.exit(1)

    # python: config.json > env > error（不再回退 sys.executable）
    python_path = config.get('python') or os.environ.get('OKWW_PYTHON')
    if not python_path:
        print(json.dumps({
            "error": "Python interpreter path not configured",
            "hint": f"Set 'python' in {CONFIG_FILE} to the interpreter with ok-ww dependencies (PySide6, etc.)"
        }))
        sys.exit(1)

    return okww_dir, python_path


OKWW_DIR, PYTHON = _load_config()
CONFIGS_DIR = OKWW_DIR / 'configs'
LOGS_DIR = OKWW_DIR / 'logs'
LOG_FILE = LOGS_DIR / 'ok-script.log'
DEVICES_FILE = CONFIGS_DIR / 'devices.json'

GAME_PROCESS = 'Client-Win64-Shipping.exe'
GAME_LAUNCH_TIMEOUT = 120  # seconds
PID_FILE = OKWW_DIR / '.okww.pid'

# 任务映射 (1-indexed, 与 config.py onetime_tasks 顺序一致)
TASK_MAP = {
    1: 'DailyTask',
    2: 'FarmEchoTask',
    3: 'AutoRogueTask',
    4: 'ForgeryTask',
    5: 'NightmareNestTask',
    6: 'SimulationTask',
    7: 'TacetTask',
    8: 'EnhanceEchoTask',
    9: 'ChangeEchoTask',
    10: 'DiagnosisTask',
}


# ─── 工具函数 ─────────────────────────────────────────────────────────────────

def output(data):
    """输出 JSON 结果到 stdout."""
    print(json.dumps(data, ensure_ascii=False, indent=2))


def is_admin():
    """检查当前进程是否有管理员权限."""
    try:
        return ctypes.windll.shell32.IsUserAnAdmin() != 0
    except Exception:
        return False


def find_game_process():
    """查找游戏进程."""
    for proc in psutil.process_iter(['pid', 'name']):
        try:
            if proc.info['name'] and proc.info['name'].lower() == GAME_PROCESS.lower():
                return proc
        except (psutil.NoSuchProcess, psutil.AccessDenied):
            continue
    return None


def find_okww_process():
    """查找 ok-ww 主进程 (python main.py).

    优先检查 PID 文件（由 run 命令写入），回退到进程扫描。
    """
    # 1. 优先检查 PID 文件
    if PID_FILE.exists():
        try:
            pid = int(PID_FILE.read_text().strip())
            proc = psutil.Process(pid)
            if proc.is_running() and proc.status() != psutil.STATUS_ZOMBIE:
                cmdline_str = ' '.join(proc.cmdline()).lower()
                if 'main.py' in cmdline_str:
                    return proc
        except (psutil.NoSuchProcess, psutil.AccessDenied, ValueError, OSError):
            pass
        # PID 文件过期，清理
        PID_FILE.unlink(missing_ok=True)

    # 2. 回退: 扫描进程，检查 cmdline + cwd
    okww_dir_lower = str(OKWW_DIR).lower()
    for proc in psutil.process_iter(['pid', 'name', 'cmdline']):
        try:
            cmdline = proc.info.get('cmdline') or []
            cmdline_str = ' '.join(cmdline).lower()
            if 'main.py' not in cmdline_str:
                continue
            # 匹配方式 1: cmdline 中包含完整路径
            if 'ok-wuthering-waves' in cmdline_str:
                return proc
            # 匹配方式 2: 检查进程工作目录
            try:
                if proc.cwd().lower() == okww_dir_lower:
                    return proc
            except (psutil.AccessDenied, psutil.NoSuchProcess):
                pass
        except (psutil.NoSuchProcess, psutil.AccessDenied):
            continue
    return None


def get_launcher_path():
    """从 devices.json 推算游戏启动器路径.

    pc_full_path 指向:
      .../Wuthering Waves Game/Client/Binaries/Win64/Client-Win64-Shipping.exe
    启动器位于上 4 级:
      .../Wuthering Waves.exe
    """
    if not DEVICES_FILE.exists():
        return None
    with open(DEVICES_FILE, 'r', encoding='utf-8') as f:
        devices = json.load(f)
    pc_full_path = devices.get('pc_full_path', '')
    if not pc_full_path:
        return None
    game_dir = Path(pc_full_path)
    # 向上 4 级: Win64 -> Binaries -> Client -> "Wuthering Waves Game"
    launcher_dir = game_dir.parent.parent.parent.parent
    launcher = launcher_dir / 'Wuthering Waves.exe'
    if launcher.exists():
        return str(launcher)
    return None


def load_task_config(task_name):
    """加载任务配置文件."""
    config_file = CONFIGS_DIR / f'{task_name}.json'
    if not config_file.exists():
        return {}
    with open(config_file, 'r', encoding='utf-8') as f:
        return json.load(f)


def save_task_config(task_name, config):
    """保存任务配置文件."""
    config_file = CONFIGS_DIR / f'{task_name}.json'
    with open(config_file, 'w', encoding='utf-8') as f:
        json.dump(config, f, ensure_ascii=False, indent=4)


def parse_value(value_str):
    """自动类型推断: bool / int / float / list / str."""
    # bool
    if value_str.lower() in ('true', 'false'):
        return value_str.lower() == 'true'
    # int
    try:
        return int(value_str)
    except ValueError:
        pass
    # float
    try:
        return float(value_str)
    except ValueError:
        pass
    # list (JSON array)
    if value_str.startswith('['):
        try:
            return json.loads(value_str)
        except json.JSONDecodeError:
            pass
    return value_str


# ─── 子命令实现 ───────────────────────────────────────────────────────────────

def cmd_status(_args):
    """检查游戏和 ok-ww 运行状态."""
    game_proc = find_game_process()
    okww_proc = find_okww_process()
    result = {
        'game_running': game_proc is not None,
        'okww_running': okww_proc is not None,
        'okww_pid': okww_proc.pid if okww_proc else None,
        'admin': is_admin(),
    }
    if game_proc:
        result['game_pid'] = game_proc.pid
    output(result)


def cmd_list_tasks(_args):
    """列出所有可用任务."""
    tasks = []
    for idx, name in TASK_MAP.items():
        config = load_task_config(name)
        tasks.append({
            'index': idx,
            'name': name,
            'has_config': bool(config),
        })
    output({'tasks': tasks})


def _parse_completion(exit_code):
    """读取日志尾部判断任务执行结果."""
    result_data = {
        'status': 'completed',
        'exit_code': exit_code,
    }

    if LOG_FILE.exists():
        try:
            with open(LOG_FILE, 'r', encoding='utf-8', errors='replace') as f:
                lines = f.readlines()
            tail_lines = lines[-30:]
            tail_text = ''.join(tail_lines)

            if 'Successfully Executed Task' in tail_text:
                result_data['result'] = 'success'
            elif any(kw in tail_text for kw in ['ERROR', 'Exception', 'Traceback']):
                result_data['result'] = 'failed'
                for line in reversed(tail_lines):
                    if any(kw in line for kw in ['ERROR', 'Exception', 'Traceback']):
                        result_data['error'] = line.strip()
                        break
            elif exit_code != 0:
                result_data['result'] = 'failed'
            else:
                result_data['result'] = 'unknown'

            result_data['log_tail'] = tail_text[-500:]
        except OSError:
            result_data['result'] = 'failed' if exit_code != 0 else 'unknown'
    else:
        result_data['result'] = 'failed' if exit_code != 0 else 'unknown'

    return result_data


def cmd_run(args):
    """启动指定任务 (非阻塞，立即返回)."""
    task_num = args.task
    if task_num not in TASK_MAP:
        output({'error': f'Invalid task number: {task_num}. Valid: 1-{len(TASK_MAP)}'})
        sys.exit(1)

    task_name = TASK_MAP[task_num]

    # 检查 ok-ww 是否已在运行
    okww_proc = find_okww_process()
    if okww_proc:
        output({
            'error': 'ok-ww is already running',
            'okww_pid': okww_proc.pid,
            'hint': 'Use "stop" to terminate the running instance first',
        })
        sys.exit(1)

    # 检查管理员权限
    if not is_admin():
        output({
            'error': 'Administrator privileges required',
            'hint': 'Run the terminal as Administrator',
        })
        sys.exit(1)

    # 启动 ok-ww 任务 (游戏启动由 ok-ww 自身的 StartController 管理)
    cmd = [PYTHON, 'main.py', '-t', str(task_num), '-e']

    # 最小化窗口启动，避免 PySide6 GUI 弹到前台
    startupinfo = subprocess.STARTUPINFO()
    startupinfo.dwFlags |= subprocess.STARTF_USESHOWWINDOW
    startupinfo.wShowWindow = 7  # SW_SHOWMINIMIZED

    proc = subprocess.Popen(
        cmd,
        cwd=str(OKWW_DIR),
        creationflags=subprocess.CREATE_NEW_PROCESS_GROUP,
        startupinfo=startupinfo,
    )
    # 保存 PID 文件供 status/stop/wait 检测
    PID_FILE.write_text(str(proc.pid))

    output({
        'status': 'started',
        'task': task_num,
        'task_name': task_name,
        'pid': proc.pid,
    })


def cmd_wait(args):
    """阻塞等待 ok-ww 进程退出并报告结果."""
    timeout = args.timeout

    okww_proc = find_okww_process()
    if not okww_proc:
        # 进程已退出 — 读取日志判断结果
        result_data = _parse_completion(exit_code=0)
        PID_FILE.unlink(missing_ok=True)
        output(result_data)
        return

    pid = okww_proc.pid
    try:
        exit_code = okww_proc.wait(timeout=timeout)
    except psutil.TimeoutExpired:
        output({'status': 'running', 'pid': pid,
                'message': f'Still running after {timeout}s'})
        return
    except psutil.NoSuchProcess:
        exit_code = 0

    result_data = _parse_completion(exit_code=exit_code)
    PID_FILE.unlink(missing_ok=True)
    output(result_data)


def cmd_config(args):
    """查看或修改任务配置."""
    task_num = args.task
    if task_num not in TASK_MAP:
        output({'error': f'Invalid task number: {task_num}. Valid: 1-{len(TASK_MAP)}'})
        sys.exit(1)

    task_name = TASK_MAP[task_num]

    if args.set:
        # 修改模式: 检查 ok-ww 是否正在运行
        okww_proc = find_okww_process()
        if okww_proc:
            output({
                'error': 'Cannot modify config while ok-ww is running',
                'okww_pid': okww_proc.pid,
                'hint': 'Stop ok-ww first with "stop" command',
            })
            sys.exit(1)

        config = load_task_config(task_name)
        for kv in args.set:
            if '=' not in kv:
                output({'error': f'Invalid format: "{kv}". Use "key=value"'})
                sys.exit(1)
            key, value = kv.split('=', 1)
            key = key.strip()
            value = value.strip()
            config[key] = parse_value(value)

        save_task_config(task_name, config)
        output({
            'status': 'updated',
            'task': task_num,
            'task_name': task_name,
            'config': config,
        })
    else:
        # 查看模式
        config = load_task_config(task_name)
        output({
            'task': task_num,
            'task_name': task_name,
            'config': config,
        })


def cmd_launch_game(_args):
    """启动游戏."""
    game_proc = find_game_process()
    if game_proc:
        output({'status': 'already_running', 'game_pid': game_proc.pid})
        return

    success = _launch_game_internal()
    if success:
        game_proc = find_game_process()
        output({
            'status': 'launched',
            'game_pid': game_proc.pid if game_proc else None,
        })
    else:
        output({'error': 'Failed to launch game within timeout'})
        sys.exit(1)


def _launch_game_internal():
    """内部: 启动游戏并等待进程出现."""
    launcher = get_launcher_path()
    if not launcher:
        output({'error': 'Cannot find game launcher. Check configs/devices.json pc_full_path'})
        return False

    try:
        subprocess.Popen([launcher], cwd=str(Path(launcher).parent))
    except OSError as e:
        output({'error': f'Failed to start launcher: {e}'})
        return False

    # 等待游戏进程出现
    start_time = time.time()
    while time.time() - start_time < GAME_LAUNCH_TIMEOUT:
        if find_game_process():
            return True
        time.sleep(2)
    return False


def cmd_logs(args):
    """查看日志."""
    tail = args.tail or 50
    if not LOG_FILE.exists():
        output({'error': f'Log file not found: {LOG_FILE}'})
        sys.exit(1)

    with open(LOG_FILE, 'r', encoding='utf-8', errors='replace') as f:
        lines = f.readlines()

    tail_lines = lines[-tail:]
    print(''.join(tail_lines), end='')


def cmd_stop(_args):
    """停止 ok-ww 进程."""
    okww_proc = find_okww_process()
    if not okww_proc:
        output({'status': 'not_running', 'message': 'ok-ww is not running'})
        return

    pid = okww_proc.pid
    try:
        parent = psutil.Process(pid)
        children = parent.children(recursive=True)
        for child in children:
            try:
                child.terminate()
            except psutil.NoSuchProcess:
                pass
        parent.terminate()
        parent.wait(timeout=10)
        PID_FILE.unlink(missing_ok=True)
        output({'status': 'stopped', 'pid': pid})
    except psutil.NoSuchProcess:
        PID_FILE.unlink(missing_ok=True)
        output({'status': 'already_exited', 'pid': pid})
    except psutil.TimeoutExpired:
        try:
            parent.kill()
            PID_FILE.unlink(missing_ok=True)
            output({'status': 'killed', 'pid': pid})
        except psutil.NoSuchProcess:
            PID_FILE.unlink(missing_ok=True)
            output({'status': 'already_exited', 'pid': pid})


# ─── CLI 入口 ─────────────────────────────────────────────────────────────────

def main():
    parser = argparse.ArgumentParser(
        prog='ww_bridge',
        description='ok-wuthering-waves 桥接脚本 - 通过 CLI 控制游戏自动化',
    )
    subparsers = parser.add_subparsers(dest='command', required=True)

    # status
    subparsers.add_parser('status', help='检查游戏和 ok-ww 运行状态')

    # list-tasks
    subparsers.add_parser('list-tasks', help='列出所有可用任务')

    # run
    p_run = subparsers.add_parser('run', help='启动指定任务')
    p_run.add_argument('task', type=int, help='任务编号 (1-10)')

    # config
    p_config = subparsers.add_parser('config', help='查看或修改任务配置')
    p_config.add_argument('task', type=int, help='任务编号 (1-10)')
    p_config.add_argument('--set', nargs='+', metavar='key=value', help='设置配置项')

    # launch-game
    subparsers.add_parser('launch-game', help='启动游戏')

    # logs
    p_logs = subparsers.add_parser('logs', help='查看日志')
    p_logs.add_argument('--tail', type=int, default=50, help='显示最后 N 行 (默认 50)')

    # wait
    p_wait = subparsers.add_parser('wait', help='等待 ok-ww 任务完成并报告结果')
    p_wait.add_argument('--timeout', type=int, default=300, help='超时秒数 (默认 300)')

    # stop
    subparsers.add_parser('stop', help='停止 ok-ww 进程')

    args = parser.parse_args()

    commands = {
        'status': cmd_status,
        'list-tasks': cmd_list_tasks,
        'run': cmd_run,
        'wait': cmd_wait,
        'config': cmd_config,
        'launch-game': cmd_launch_game,
        'logs': cmd_logs,
        'stop': cmd_stop,
    }

    commands[args.command](args)


if __name__ == '__main__':
    main()
