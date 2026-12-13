# -*- coding: utf-8 -*-
"""
patent_scan_v3.py, structural representability measured from the text alone

For each patent:
  n_mark      number of distinct reference numerals, how far the parts can be told apart
  v_R ... v_F count of each of the five joint verbs, deduplicated per sentence
  m_act       number of actuators, deduplicated by numeral
  n_dim       number of quantities that carry a unit
  funcs       which of the seven functions are hit
  gaps        which evidence gaps are hit
  timing      whether a simultaneity is claimed
  rep         representable, partial or insufficient

The rule for representable, the smallest set that can be defended:
  at least 8 numerals, at least 5 joint pairs and at least 1 actuator
Below that the part and joint table cannot close and a reconstruction cannot start.

The patterns below are the parser itself, so they match the wording of the Chinese
claims and of the Chinese titles. They are not comments and are not translated.

Usage: python3 patent_scan_v3.py <pdf_dir> <out_csv>
"""
import os, re, sys, csv, subprocess

NUM = r'[\(（]\s*(\d{1,3})\s*[\)）]'
JOINTS = [('R', r'(转动式连接|转动连接|转动配合|铰接|销接|枢接|转动式|可转动|轴接)'),
          ('P', r'(滑动式连接|滑动连接|滑动配合|移动式连接|可滑动|导向配合|滑套)'),
          ('G', r'(啮合|齿轮齿条|传动配合|齿合)'),
          ('C', r'(抵接|接触配合|滚动接触|凸轮)'),
          ('F', r'(固定连接|固定于|固接|固连|焊接|一体成型|一体式|螺纹连接)')]
ACT = r'(电机|马达|气缸|液压缸|油缸|电推杆|电动推杆|舵机|伺服)'
FUNC = {'1': r'(对位|定位|对准|对中)', '2': r'(贴合|贴紧|密贴|贴靠|自适应|随形|吻合|吸附)',
        '3': r'(连接|系固|系泊|绑扎)', '4': r'(保持|维持|锁定|锁紧|夹紧|夹持|夹住|夹牢|压紧|压住|张紧)',
        '5': r'(失效|断电|应急|备用|保压|储能|棘轮|棘爪|机械锁|自锁)',
        '6': r'(释放|脱开|解开|松脱|解脱|放绳|抛放|解锁|掉落|落下|放开|松开)',
        '7': r'(检测|传感|监测|反馈|真空计|压力表|报警)'}
GAP = {'P': r'(偏心位置|偏心销|相位)', 'X': r'(同轴)',
       'D': r'(固定连接[^。；]{0,40}滑动式连接|滑动式连接[^。；]{0,40}固定连接)'}
DIM = r'\d+(?:\.\d+)?\s*(?:mm|毫米|cm|厘米|kN|MPa|N·m|度|°)'

def txt_of(p):
    r = subprocess.run(['pdftotext', '-layout', '-enc', 'UTF-8', p, '-'],
                       capture_output=True, timeout=60)
    return r.stdout.decode('utf-8', 'ignore')

def main():
    d, out = sys.argv[1], sys.argv[2]
    rows = []
    files = sorted(f for f in os.listdir(d) if f.lower().endswith('.pdf'))
    for i, f in enumerate(files, 1):
        raw = txt_of(os.path.join(d, f))
        if len(raw) < 200:
            continue
        s = re.sub(r'\s+', '', raw)
        s = re.sub(r'附图标记[：:][\s\S]{0,3000}', '', s)
        stem = re.sub(r'\.pdf$', '', f, flags=re.I)
        cls = 'process' if re.search(
            r'(方法|工艺|系统|计算|规划|设计|流程|算法|模型|评估|预测|优化|管理)', stem) else 'device'

        marks = {int(x) for x in re.findall(NUM, s)}
        cnt = {}
        for tag, pat in JOINTS:
            n = 0
            for cl in re.split(r'[。；]', s):
                nums = {int(x) for x in re.findall(NUM, cl)}
                if len(nums) >= 2 and re.search(pat, cl):
                    n += 1
            cnt[tag] = n
        n_joint = sum(cnt.values())

        acts = set()
        for m in re.finditer(ACT, s):
            seg = s[max(0, m.start() - 20): m.start() + 20]
            nm = re.search(NUM, seg)
            acts.add(nm.group(1) if nm else 'x')

        if len(marks) >= 8 and n_joint >= 5 and len(acts) >= 1:
            rep = 'representable'
        elif len(marks) >= 5 and n_joint >= 2:
            rep = 'partial'
        else:
            rep = 'insufficient'

        rows.append(dict(
            patent=f[:12], cls=cls, n_mark=len(marks), n_joint=n_joint,
            v_R=cnt['R'], v_P=cnt['P'], v_G=cnt['G'], v_C=cnt['C'], v_F=cnt['F'],
            m_act=len(acts),
            n_dim=len(re.findall(DIM, s)),
            n_func=sum(1 for v in FUNC.values() if re.search(v, s)),
            funcs=''.join(k for k, v in FUNC.items() if re.search(v, s)),
            n_gap=sum(1 for v in GAP.values() if re.search(v, s)),
            gaps=''.join(k for k, v in GAP.items() if re.search(v, s)),
            timing=int(bool(re.search(r'(同时|同步|一并|随动)', s))),
            seal=int(bool(re.search(FUNC['2'], s))),
            lock=int(bool(re.search(FUNC['4'], s))),
            failsafe=int(bool(re.search(FUNC['5'], s))),
            rep=rep))
        if i % 20 == 0:
            print(f'  {i}/{len(files)}', flush=True)

    with open(out, 'w', newline='', encoding='utf-8') as fh:
        w = csv.DictWriter(fh, fieldnames=list(rows[0].keys()))
        w.writeheader(); w.writerows(rows)

    dev = [r for r in rows if r['cls'] == 'device']
    print(f'\n{len(rows)} patents in all, {len(dev)} devices, {len(rows)-len(dev)} process patents')
    for v in ('representable', 'partial', 'insufficient'):
        k = [r for r in dev if r['rep'] == v]
        print(f'  {v:13s} {len(k):3d}  ({100*len(k)/max(1,len(dev)):.0f}%)')
    import statistics as st
    print(f'devices: median numerals {st.median([r["n_mark"] for r in dev]):.0f}, '
          f'median joint pairs {st.median([r["n_joint"] for r in dev]):.0f}, '
          f'median actuators {st.median([r["m_act"] for r in dev]):.0f}')
    print(f'joints: R {sum(r["v_R"] for r in dev)}  P {sum(r["v_P"] for r in dev)}  '
          f'G {sum(r["v_G"] for r in dev)}  C {sum(r["v_C"] for r in dev)}  '
          f'F {sum(r["v_F"] for r in dev)}')
    print(f'no dimension at all {sum(1 for r in dev if r["n_dim"]==0)}, '
          f'with a simultaneity claim {sum(r["timing"] for r in dev)}')
    print(f'CSV -> {out}')

if __name__ == '__main__':
    main()