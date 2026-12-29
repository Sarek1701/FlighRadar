import json
import re
from collections import defaultdict
import pdfplumber

PDF_PATH = "7340.2R Basic dtd 10-29-26 - 7340.2R_CNT_Bsc_dtd_10-29-26_Final.pdf"


def extract_designators(pdf_path: str, keep_duplicates: bool = False) -> dict[str,str]:
    entries = []

    with pdfplumber.open(pdf_path) as pdf:
        for page in pdf.pages:
            words = page.extract_words(keep_blank_chars=False, use_text_flow=False, x_tolerance=1, y_tolerance=3)
            body = [
                w for w in words
                if 224 <= w["top"] <= 745
                and not (len(w["text"]) == 1 and w["text"].isupper() and 290 < w["x0"] < 330)
            ]
            body.sort(key=lambda w: (round(w["top"] / 5.0), w["x0"]))

            rows = []
            cur_y = None
            cur_row = []
            for w in body:
                y_key = round(w["top"] / 5.0)
                if cur_y is None or abs(y_key - cur_y) > 1:
                    if cur_row:
                        rows.append(cur_row)
                    cur_row = [w]
                    cur_y = y_key
                else:
                    cur_row.append(w)
            if cur_row:
                rows.append(cur_row)

            current = None
            for row_words in rows:
                row_words.sort(key=lambda w: w["x0"])
                col_code, col_comp = [], []
                for w in row_words:
                    txt = w["text"].strip()
                    if not txt:
                        continue
                    if w["x0"] < 115:
                        col_code.append(txt)
                    elif w["x0"] < 338:
                        col_comp.append(txt)

                code = "".join(col_code).strip()
                company = " ".join(col_comp).strip().replace("Designator/Aircraft Company/Telephony", "")

                if re.fullmatch(r"[A-Z0-9]{3}", code):
                    if current is not None:
                        entries.append(current)
                    current = {"code": code, "company": company}
                elif current is not None and company:
                    current["company"] = f"{current['company']} {company}".strip()

            if current is not None:
                entries.append(current)

    if keep_duplicates:
        grouped = defaultdict(list)
        for e in entries:
            if e["company"] not in grouped[e["code"]]:
                grouped[e["code"]].append(e["company"])
        return dict(grouped)

    result = {}
    for e in entries:
        result.setdefault(e["code"], e["company"])
    return result


if __name__ == "__main__":
    indicatifs = extract_designators(PDF_PATH, keep_duplicates=False)
    with open("callsigns.json", "w", encoding="utf-8") as f:
        json.dump(indicatifs, f, ensure_ascii=False, indent=2)
    print(f"{len(indicatifs)} indicatifs extraits.")