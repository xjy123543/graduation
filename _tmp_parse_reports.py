from pathlib import Path
import re

root = Path(r"e:/Desktop/bishe_code/selection_phase2/by_target")

for i in range(1, 11):
    p = root / str(i) / "correlation_mantel_report.md"
    txt = p.read_text(encoding="utf-8")
    print(f"=== GROUP {i} ===")

    m_targets = re.search(r"- 设定目标变量: (.+)", txt)
    if m_targets:
        print("targets:", m_targets.group(1).strip())

    # split by each target section
    parts = re.split(r"\n## 目标变量：", txt)
    for part in parts[1:]:
        lines = part.splitlines()
        target = lines[0].strip()
        m_cand = re.search(r"- 候选特征数: (\d+)", part)
        m_pass = re.search(r"- Mantel 检验通过数\(p<0\.05\): (\d+)", part)
        cand = int(m_cand.group(1)) if m_cand else None
        passed = int(m_pass.group(1)) if m_pass else None
        ratio = passed / cand if (cand and passed is not None) else None
        print(f"target={target} pass={passed}/{cand} ratio={ratio:.3f}" if ratio is not None else f"target={target}")

        # top 5 rows from Top20 table
        top20_start = part.find("### 综合相关度由强到弱（Top 20）")
        if top20_start != -1:
            sub = part[top20_start:]
            table_lines = [ln for ln in sub.splitlines() if ln.strip().startswith("|")]
            # first two are header+sep
            rows = table_lines[2:7]
            for r in rows:
                cols = [c.strip() for c in r.strip().strip("|").split("|")]
                if len(cols) >= 7:
                    rank, feat, score, sp, mr, mp, ms = cols[:7]
                    print(f"  #{rank} {feat} score={score} sp={sp} mr={mr} mp={mp} {ms}")
    print()
