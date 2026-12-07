#!/usr/bin/env python3
"""按向量文件驱动真实引擎，逐行比对 .circ 的输出。

用法:
    python scripts/check_vectors.py scripts/vectors/lab4.json --dir <已完成目录/myshixun>
    LAB_CIRC_DIR=<已完成目录/myshixun> python scripts/check_vectors.py scripts/vectors/lab4.json

向量文件格式:
    {"lab": "lab4",
     "cases": [
       {"file": "lab4.4.circ", "circuit": "Shifter32",
        "outputs": ["DataOut"],
        "rows": [{"in": {"DataIn": "bbbbbbbb", "shamt": "7", "L/R": "1", "A/L": "1"},
                  "out": {"DataOut": "dddddddd"}}]}
     ]}

输入按 .circ 里的真实 Pin label 取值；`file` 相对 `--dir` 解析。输出按整数比对，
十六进制字符串不需要补前导零。返回码：0 全对，1 有错，2 环境或电路文件缺失。
"""
import argparse
import json
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)

from runner import run, setline


def parse_hex(text):
    """向量里的数值一律按十六进制读，允许带 0x 前缀。"""
    s = str(text).strip()
    if s.lower().startswith('0x'):
        s = s[2:]
    return int(s, 16)


def read_value(raw):
    """snap 返回的字符串转整数；未定义与错误标记返回 None。

    CircRun 把未定义单比特打成 `X`、多比特错误打成 `ERR`、空值打成 `NULL`；
    其余一律按十六进制读，`e5` 是 229，不是未定义。
    """
    if raw is None:
        return None
    s = raw.strip()
    if s.upper() in ('X', 'ERR', 'NULL'):
        return None
    return int(s, 16)


def check_case(case, circ_dir, verbose):
    path = os.path.join(circ_dir, case['file'])
    if not os.path.exists(path):
        # 只打印文件名：错误输出常被粘进报告，不该带出本机目录
        print('[缺失] %s' % case['file'])
        return None, 0, 0

    total = 0
    failed = 0
    print('== %s / %s' % (case['file'], case['circuit']))
    for index, row in enumerate(case['rows']):
        total += 1
        pins = {name: parse_hex(value) for name, value in row['in'].items()}
        result = run(path, case['circuit'], [setline(pins), 'snap'], timeout=600)
        if result['errors']:
            failed += 1
            print('  [%02d] ERR %s' % (index, result['errors'][0]))
            continue
        if not result['snaps']:
            failed += 1
            print('  [%02d] 没有 snap，检查电路名是否写对' % index)
            continue
        snap = result['snaps'][-1]
        bad = []
        for name in case['outputs']:
            expect = parse_hex(row['out'][name])
            actual = read_value(snap.get(name))
            if actual != expect:
                bad.append('%s 期望 %x 实际 %s' % (name, expect, snap.get(name)))
        if bad:
            failed += 1
            print('  [%02d] FAIL %s' % (index, '；'.join(bad)))
        elif verbose:
            print('  [%02d] OK %s' % (index, pins))
    return True, total, failed


def main():
    parser = argparse.ArgumentParser(description='按向量文件逐行核对 .circ 输出')
    parser.add_argument('vectors', help='向量 JSON 文件')
    parser.add_argument('--dir', default=os.environ.get('LAB_CIRC_DIR'),
                        help='存放 .circ 的目录，缺省读环境变量 LAB_CIRC_DIR')
    parser.add_argument('--only', help='只跑某个电路文件，如 lab4.5.circ')
    parser.add_argument('-v', '--verbose', action='store_true', help='打印通过的行')
    args = parser.parse_args()

    if not args.dir:
        print('缺少电路目录：给 --dir，或设置 LAB_CIRC_DIR。')
        return 2
    if not os.path.isdir(args.dir):
        print('电路目录不存在：%s' % args.dir)
        return 2

    try:
        with open(args.vectors, encoding='utf-8') as handle:
            data = json.load(handle)
        cases = data['cases']
    except (OSError, json.JSONDecodeError) as err:
        print('向量文件读取失败: %s' % err)
        return 2
    except KeyError:
        print('向量文件缺少 cases 键: %s' % os.path.basename(args.vectors))
        return 2

    total = 0
    failed = 0
    missing = 0
    for case in cases:
        if args.only and case.get('file') != args.only:
            continue
        try:
            ok, case_total, case_failed = check_case(case, args.dir, args.verbose)
        except (KeyError, ValueError) as err:
            print('[格式错误] %s: %s' % (case.get('file', '?'), err))
            return 2
        if ok is None:
            missing += 1
            continue
        total += case_total
        failed += case_failed

    print('')
    print('%s：%d 行，失败 %d 行，缺失文件 %d 个' % (data.get('lab', 'vectors'), total, failed, missing))
    if missing:
        return 2
    if total == 0:
        print('未执行任何用例：检查 --only 与向量文件的 cases / rows')
        return 2
    return 0 if failed == 0 else 1


if __name__ == '__main__':
    sys.exit(main())
