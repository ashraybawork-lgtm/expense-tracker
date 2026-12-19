import sqlite3
import expense_tracker as et


def make_conn(tmp_path):
    return et.get_conn(tmp_path / "test.db")


def test_add_and_list(tmp_path):
    conn = make_conn(tmp_path)
    et.add_expense(conn, 250.0, "Food", "lunch", "2026-12-01")
    rows = et.list_expenses(conn)
    assert len(rows) == 1
    assert rows[0]["category"] == "food"


def test_filter_by_month(tmp_path):
    conn = make_conn(tmp_path)
    et.add_expense(conn, 100, "food", when="2026-11-10")
    et.add_expense(conn, 200, "food", when="2026-12-10")
    assert len(et.list_expenses(conn, month="2026-12")) == 1


def test_edit_and_delete(tmp_path):
    conn = make_conn(tmp_path)
    eid = et.add_expense(conn, 100, "travel", when="2026-12-01")
    assert et.edit_expense(conn, eid, amount=150)
    assert et.list_expenses(conn)[0]["amount"] == 150
    assert et.delete_expense(conn, eid)
    assert not et.delete_expense(conn, eid)


def test_summary(tmp_path):
    conn = make_conn(tmp_path)
    et.add_expense(conn, 100, "food", when="2026-12-01")
    et.add_expense(conn, 50, "food", when="2026-12-02")
    et.add_expense(conn, 300, "rent", when="2026-12-03")
    s = et.monthly_summary(conn, "2026-12")
    assert s[0]["category"] == "rent"
    assert s[1]["total"] == 150


def test_export_csv(tmp_path):
    conn = make_conn(tmp_path)
    et.add_expense(conn, 100, "food", when="2026-12-01")
    out = tmp_path / "out.csv"
    assert et.export_csv(conn, out) == 1
    assert out.read_text().startswith("id,date,category,amount,note")
