#!/usr/bin/env python3
import sys
import os
import json
import time
from datetime import datetime, date

DATA_FILE = os.path.expanduser('~/.pomodoro.json')


def load_data():
    if not os.path.exists(DATA_FILE):
        return {}
    try:
        with open(DATA_FILE, 'r') as f:
            return json.load(f)
    except (json.JSONDecodeError, IOError):
        return {}


def save_data(data):
    with open(DATA_FILE, 'w') as f:
        json.dump(data, f, ensure_ascii=False, indent=2)


def record_pomodoro(task_name):
    data = load_data()
    today = date.today().isoformat()
    if today not in data:
        data[today] = []
    data[today].append({
        'task': task_name,
        'completed_at': datetime.now().isoformat()
    })
    save_data(data)


def format_time(seconds):
    mins, secs = divmod(seconds, 60)
    return f'{mins:02d}:{secs:02d}'


def countdown(total_seconds, task_name, is_work=True):
    start_time = time.time()
    try:
        while True:
            elapsed = time.time() - start_time
            remaining = total_seconds - elapsed
            if remaining <= 0:
                break
            mm, ss = divmod(int(remaining + 0.5), 60)
            print(f'\r剩余：{mm:02d}:{ss:02d}  ', end='', flush=True)
            time.sleep(0.5)
        print('\r' + ' ' * 15 + '\r', end='', flush=True)
        return True
    except KeyboardInterrupt:
        print('\r' + ' ' * 15 + '\r', end='', flush=True)
        print('已放弃本次番茄，未记录')
        return False


def cmd_start(task_name):
    print(f'🍅 开始番茄: {task_name} (25分钟)')
    completed = countdown(25 * 60, task_name, is_work=True)
    if completed:
        record_pomodoro(task_name)
        print(f'✅ 番茄完成! {task_name}')
        print('\a')
        time.sleep(0.5)
        print('\a')


def cmd_break():
    print('☕ 短休息 (5分钟)')
    completed = countdown(5 * 60, '休息', is_work=False)
    if completed:
        print('✅ 休息结束!')
        print('\a')


def cmd_log():
    data = load_data()
    today = date.today().isoformat()
    today_items = data.get(today, [])
    count = len(today_items)
    print(f'📅 {today}  共完成 {count} 个番茄\n')
    if count == 0:
        print('  今天还没有完成番茄，加油! 💪')
    else:
        for i, item in enumerate(today_items, 1):
            completed_at = datetime.fromisoformat(item['completed_at']).strftime('%H:%M')
            print(f'  {i:2d}. 🍅 {item["task"]}  ({completed_at})')
    print()


def main():
    if len(sys.argv) < 2:
        print('用法:')
        print('  python pomodoro.py start <任务名>  开始25分钟工作')
        print('  python pomodoro.py break            开始5分钟休息')
        print('  python pomodoro.py log              查看今日记录')
        sys.exit(1)

    command = sys.argv[1]

    if command == 'start':
        if len(sys.argv) < 3:
            print('错误: 请提供任务名')
            print('用法: python pomodoro.py start <任务名>')
            sys.exit(1)
        task_name = sys.argv[2]
        cmd_start(task_name)
    elif command == 'break':
        cmd_break()
    elif command == 'log':
        cmd_log()
    else:
        print(f'未知命令: {command}')
        print('可用命令: start, break, log')
        sys.exit(1)


if __name__ == '__main__':
    main()
