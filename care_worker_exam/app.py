#!/usr/bin/env python3
"""介護福祉士試験対策ツール - メインアプリケーション"""

import json
import os
import random
import sys
from datetime import datetime
from pathlib import Path

# データファイルのパス
BASE_DIR = Path(__file__).parent
QUESTIONS_FILE = BASE_DIR / "questions.json"
HISTORY_FILE = BASE_DIR / "history.json"


def load_questions():
    """問題バンクを読み込む"""
    with open(QUESTIONS_FILE, "r", encoding="utf-8") as f:
        return json.load(f)


def load_history():
    """回答履歴を読み込む"""
    if HISTORY_FILE.exists():
        with open(HISTORY_FILE, "r", encoding="utf-8") as f:
            return json.load(f)
    return {"sessions": [], "wrong_questions": {}}


def save_history(history):
    """回答履歴を保存する"""
    with open(HISTORY_FILE, "w", encoding="utf-8") as f:
        json.dump(history, f, ensure_ascii=False, indent=2)


def clear_screen():
    """画面をクリアする"""
    os.system("cls" if os.name == "nt" else "clear")


def print_header(title):
    """ヘッダーを表示する"""
    width = 50
    print("=" * width)
    print(f"  {title}")
    print("=" * width)
    print()


def print_separator():
    print("-" * 50)


def get_input(prompt, valid_options=None):
    """ユーザー入力を取得する"""
    while True:
        try:
            value = input(prompt).strip()
        except (EOFError, KeyboardInterrupt):
            print("\n終了します。")
            sys.exit(0)
        if valid_options is None:
            return value
        if value in valid_options:
            return value
        print(f"  ※ 有効な選択肢: {', '.join(valid_options)}")


def show_main_menu():
    """メインメニューを表示する"""
    clear_screen()
    print_header("介護福祉士試験対策ツール")
    print("  1. 模擬試験を受ける")
    print("  2. 間違えた問題の類題で復習する")
    print("  3. 成績を確認する")
    print("  4. 間違えた問題の履歴をリセットする")
    print("  0. 終了する")
    print()
    return get_input("選択してください > ", ["0", "1", "2", "3", "4"])


def select_subject(data):
    """科目を選択する"""
    clear_screen()
    print_header("科目選択")
    subjects = data["subjects"]
    print("  0. 全科目（ランダム出題）")
    for i, subj in enumerate(subjects, 1):
        print(f"  {i}. {subj['name']}（{len(subj['questions'])}問）")
    print()
    valid = [str(i) for i in range(len(subjects) + 1)]
    choice = get_input("科目を選択してください > ", valid)
    return int(choice)


def select_question_count(max_count):
    """出題数を選択する"""
    print(f"\n出題数を入力してください（1〜{max_count}）: ", end="")
    while True:
        try:
            value = input().strip()
        except (EOFError, KeyboardInterrupt):
            print("\n終了します。")
            sys.exit(0)
        if value.isdigit() and 1 <= int(value) <= max_count:
            return int(value)
        print(f"  ※ 1〜{max_count}の数値を入力してください: ", end="")


def run_quiz(questions, subject_name=""):
    """クイズを実行し、結果を返す"""
    results = []
    total = len(questions)

    for i, q in enumerate(questions, 1):
        clear_screen()
        if subject_name:
            print(f"【{subject_name}】", end=" ")
        print(f"問題 {i}/{total}")
        print_separator()
        print()
        print(f"  {q['text']}")
        print()
        for j, choice in enumerate(q["choices"], 1):
            print(f"    {j}. {choice}")
        print()

        valid_answers = [str(j) for j in range(1, len(q["choices"]) + 1)]
        answer = get_input("回答を入力してください > ", valid_answers)
        user_answer = int(answer) - 1
        correct = user_answer == q["answer"]

        print()
        if correct:
            print("  ✓ 正解！")
        else:
            print("  ✗ 不正解...")
            print(f"  正解: {q['answer'] + 1}. {q['choices'][q['answer']]}")

        print()
        print(f"  【解説】{q['explanation']}")
        print()

        results.append({
            "question_id": q["id"],
            "correct": correct,
            "user_answer": user_answer,
            "correct_answer": q["answer"],
        })

        if i < total:
            input("Enterキーで次の問題へ...")

    return results


def show_quiz_results(results, questions):
    """クイズの結果を表示する"""
    clear_screen()
    correct_count = sum(1 for r in results if r["correct"])
    total = len(results)
    rate = (correct_count / total * 100) if total > 0 else 0

    print_header("試験結果")
    print(f"  正解数: {correct_count} / {total}")
    print(f"  正答率: {rate:.1f}%")
    print()

    if rate >= 80:
        print("  ★ 素晴らしい成績です！この調子で頑張りましょう！")
    elif rate >= 60:
        print("  ★ 合格圏内です。間違えた問題を復習しましょう！")
    else:
        print("  ★ もう少し頑張りましょう。類題で復習することをお勧めします！")

    # 間違えた問題を表示
    wrong = [(r, q) for r, q in zip(results, questions) if not r["correct"]]
    if wrong:
        print()
        print_separator()
        print("  【間違えた問題一覧】")
        print()
        for r, q in wrong:
            print(f"  ・{q['text'][:40]}...")
            print(f"    あなたの回答: {q['choices'][r['user_answer']]}")
            print(f"    正解: {q['choices'][q['answer']]}")
            print()

    print()
    input("Enterキーでメニューに戻る...")


def run_mock_exam(data, history):
    """模擬試験モードを実行する"""
    subject_idx = select_subject(data)

    if subject_idx == 0:
        # 全科目からランダム出題
        all_questions = []
        for subj in data["subjects"]:
            all_questions.extend(subj["questions"])
        subject_name = "全科目"
        max_count = len(all_questions)
    else:
        subj = data["subjects"][subject_idx - 1]
        all_questions = subj["questions"]
        subject_name = subj["name"]
        max_count = len(all_questions)

    count = select_question_count(max_count)
    questions = random.sample(all_questions, count)
    random.shuffle(questions)

    results = run_quiz(questions, subject_name)

    # 履歴を保存
    session = {
        "date": datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
        "subject": subject_name,
        "total": len(results),
        "correct": sum(1 for r in results if r["correct"]),
        "results": results,
    }
    history["sessions"].append(session)

    # 間違えた問題を記録
    for r, q in zip(results, questions):
        if not r["correct"]:
            qid = q["id"]
            if qid not in history["wrong_questions"]:
                history["wrong_questions"][qid] = {
                    "count": 0,
                    "tags": q.get("tags", []),
                    "subject_id": _find_subject_id(data, qid),
                }
            history["wrong_questions"][qid]["count"] += 1

    save_history(history)

    show_quiz_results(results, questions)


def _find_subject_id(data, question_id):
    """問題IDから科目IDを取得する"""
    for subj in data["subjects"]:
        for q in subj["questions"]:
            if q["id"] == question_id:
                return subj["id"]
    return ""


def _find_question_by_id(data, question_id):
    """問題IDから問題データを取得する"""
    for subj in data["subjects"]:
        for q in subj["questions"]:
            if q["id"] == question_id:
                return q
    return None


def run_review_mode(data, history):
    """類題復習モードを実行する"""
    clear_screen()
    print_header("間違えた問題の類題で復習")

    wrong_qs = history.get("wrong_questions", {})
    if not wrong_qs:
        print("  まだ間違えた問題がありません。")
        print("  まずは模擬試験を受けてみましょう！")
        print()
        input("Enterキーでメニューに戻る...")
        return

    # 間違えた問題のタグを収集
    wrong_tags = set()
    wrong_subject_ids = set()
    for qid, info in wrong_qs.items():
        wrong_tags.update(info.get("tags", []))
        sid = info.get("subject_id", "")
        if sid:
            wrong_subject_ids.add(sid)

    # タグが一致する問題（間違えた問題自身も含む）を収集
    similar_questions = []
    wrong_qids = set(wrong_qs.keys())

    for subj in data["subjects"]:
        if subj["id"] not in wrong_subject_ids:
            continue
        for q in subj["questions"]:
            q_tags = set(q.get("tags", []))
            if q_tags & wrong_tags:
                similar_questions.append(q)

    if not similar_questions:
        print("  類題が見つかりませんでした。")
        print()
        input("Enterキーでメニューに戻る...")
        return

    # 間違えた問題自体を優先的に出題
    wrong_list = [q for q in similar_questions if q["id"] in wrong_qids]
    other_list = [q for q in similar_questions if q["id"] not in wrong_qids]

    # 間違えた問題を先頭に、残りをシャッフルして結合
    random.shuffle(wrong_list)
    random.shuffle(other_list)
    ordered = wrong_list + other_list

    # 重複排除
    seen = set()
    unique = []
    for q in ordered:
        if q["id"] not in seen:
            seen.add(q["id"])
            unique.append(q)

    max_count = len(unique)
    print(f"  間違えた問題の関連問題: {max_count}問")
    print(f"  （間違い回数が多い分野を優先的に出題します）")
    print()

    count = select_question_count(max_count)
    questions = unique[:count]

    results = run_quiz(questions, "復習モード")

    # 履歴を保存
    session = {
        "date": datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
        "subject": "復習モード",
        "total": len(results),
        "correct": sum(1 for r in results if r["correct"]),
        "results": results,
    }
    history["sessions"].append(session)

    # 正解した問題は間違い記録から削除
    for r, q in zip(results, questions):
        if r["correct"] and q["id"] in history["wrong_questions"]:
            info = history["wrong_questions"][q["id"]]
            info["count"] -= 1
            if info["count"] <= 0:
                del history["wrong_questions"][q["id"]]

    # 間違えた問題を更新
    for r, q in zip(results, questions):
        if not r["correct"]:
            qid = q["id"]
            if qid not in history["wrong_questions"]:
                history["wrong_questions"][qid] = {
                    "count": 0,
                    "tags": q.get("tags", []),
                    "subject_id": _find_subject_id(data, qid),
                }
            history["wrong_questions"][qid]["count"] += 1

    save_history(history)

    show_quiz_results(results, questions)


def show_statistics(history):
    """成績統計を表示する"""
    clear_screen()
    print_header("成績統計")

    sessions = history.get("sessions", [])
    if not sessions:
        print("  まだ試験を受けていません。")
        print()
        input("Enterキーでメニューに戻る...")
        return

    # 全体統計
    total_questions = sum(s["total"] for s in sessions)
    total_correct = sum(s["correct"] for s in sessions)
    overall_rate = (total_correct / total_questions * 100) if total_questions > 0 else 0

    print(f"  受験回数: {len(sessions)}回")
    print(f"  総問題数: {total_questions}問")
    print(f"  総正解数: {total_correct}問")
    print(f"  総正答率: {overall_rate:.1f}%")
    print()

    # 科目別統計
    print_separator()
    print("  【科目別成績】")
    print()
    subject_stats = {}
    for s in sessions:
        name = s["subject"]
        if name not in subject_stats:
            subject_stats[name] = {"total": 0, "correct": 0}
        subject_stats[name]["total"] += s["total"]
        subject_stats[name]["correct"] += s["correct"]

    for name, stats in subject_stats.items():
        rate = (stats["correct"] / stats["total"] * 100) if stats["total"] > 0 else 0
        bar_len = int(rate / 5)
        bar = "█" * bar_len + "░" * (20 - bar_len)
        print(f"  {name}")
        print(f"    {bar} {rate:.1f}% ({stats['correct']}/{stats['total']})")
        print()

    # 直近5回の成績推移
    print_separator()
    print("  【直近の成績推移】")
    print()
    recent = sessions[-5:]
    for s in recent:
        rate = (s["correct"] / s["total"] * 100) if s["total"] > 0 else 0
        print(f"  {s['date']}  {s['subject']}")
        print(f"    {s['correct']}/{s['total']} ({rate:.1f}%)")
        print()

    # 間違い頻出問題
    wrong_qs = history.get("wrong_questions", {})
    if wrong_qs:
        print_separator()
        print("  【よく間違える問題】")
        print()
        sorted_wrong = sorted(wrong_qs.items(), key=lambda x: x[1]["count"], reverse=True)
        for qid, info in sorted_wrong[:5]:
            print(f"  ・{qid} (間違い{info['count']}回)")
            print(f"    タグ: {', '.join(info.get('tags', []))}")
            print()

    input("Enterキーでメニューに戻る...")


def reset_history(history):
    """間違えた問題の履歴をリセットする"""
    clear_screen()
    print_header("履歴リセット")
    print("  間違えた問題の記録をリセットしますか？")
    print("  （成績履歴は保持されます）")
    print()
    choice = get_input("  リセットする場合は 'y' を入力 > ")
    if choice.lower() == "y":
        history["wrong_questions"] = {}
        save_history(history)
        print("\n  リセットしました。")
    else:
        print("\n  キャンセルしました。")
    print()
    input("Enterキーでメニューに戻る...")


def main():
    """メイン関数"""
    data = load_questions()
    history = load_history()

    while True:
        choice = show_main_menu()

        if choice == "1":
            run_mock_exam(data, history)
        elif choice == "2":
            run_review_mode(data, history)
        elif choice == "3":
            show_statistics(history)
        elif choice == "4":
            reset_history(history)
        elif choice == "0":
            clear_screen()
            print("お疲れさまでした！頑張って合格を目指しましょう！")
            print()
            break


if __name__ == "__main__":
    main()
