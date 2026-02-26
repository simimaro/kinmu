"""python -m care_worker_exam で実行できるようにするエントリーポイント"""
import sys

if "--cli" in sys.argv:
    from care_worker_exam.app import main
else:
    from care_worker_exam.web import main

main()
