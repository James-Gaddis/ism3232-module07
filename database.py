# database.py
# Author: James Gaddis

import sqlite3


def query_all(db_file, sql, values=()):
    conn = sqlite3.connect(db_file)
    conn.row_factory = sqlite3.Row
    rows = conn.execute(sql, values).fetchall()
    conn.close()
    return [dict(row) for row in rows]


def query_one(db_file, sql, values=()):
    rows = query_all(db_file, sql, values)
    if rows == []:
        return None
    return rows[0]


def change(db_file, sql, values=()):
    conn = sqlite3.connect(db_file)
    cursor = conn.execute(sql, values)
    conn.commit()
    row_id = cursor.lastrowid
    conn.close()
    return row_id


def create_tables(db_file):
    with open("schema.sql") as f:
        script = f.read()
    conn = sqlite3.connect(db_file)
    conn.executescript(script)
    conn.commit()
    conn.close()


def find_appointment(db_file, appointment_id):
    """Find an appointment using its appointment ID."""
    return query_one(
        db_file,
        "SELECT * FROM appointments WHERE appointment_id = ?",
        (appointment_id,),
    )


def find_product(db_file, name):
    """Find a product and return its price and stock."""
    return query_one(
        db_file, "SELECT * FROM products WHERE name = ? COLLATE NOCASE", (name,)
    )


def product_names(db_file):
    rows = query_all(db_file, "SELECT name FROM products")
    return [row["name"] for row in rows]


def add_change_request(db_file, appointment_id, new_time):
    if find_appointment(db_file, appointment_id) is None:
        return None

    return change(
        db_file,
        """
        INSERT INTO change_appointment (appointment_id, new_time)
        VALUES (?, ?)
        """,
        (appointment_id, new_time),
    )


def find_request(db_file, number):
    """Find a rescheduling request using its request number."""
    return query_one(
        db_file, "SELECT * FROM change_appointment WHERE number = ?", (number,)
    )


def waiting_requests(db_file):
    """Return all requests waiting for staff approval."""
    return query_all(
        db_file,
        """
        SELECT * FROM change_appointment
        WHERE status = 'under review'
        ORDER BY number
        """,
    )


def approve_request(db_file, number):
    """Update the appointment time and mark the request approved."""
    with sqlite3.connect(db_file) as conn:
        conn.execute("BEGIN IMMEDIATE")
        conn.row_factory = sqlite3.Row

        request = conn.execute(
            """
            SELECT * FROM change_appointment
            WHERE number = ? AND status = 'under review'
            """,
            (number,),
        ).fetchone()

        if request is None:
            return False

        cursor = conn.execute(
            """
            UPDATE appointments
            SET availability = ?
            WHERE appointment_id = ?
            """,
            (request["new_time"], request["appointment_id"]),
        )

        if cursor.rowcount == 0:
            return False

        conn.execute(
            """
            UPDATE change_appointment
            SET status = 'approved'
            WHERE number = ?
            """,
            (number,),
        )

    return True


def reject_request(db_file, number):
    """Reject a rescheduling request without changing the appointment."""
    with sqlite3.connect(db_file) as conn:
        cursor = conn.execute(
            """
            UPDATE change_appointment
            SET status = 'rejected'
            WHERE number = ? AND status = 'under review'
            """,
            (number,),
        )

        return cursor.rowcount > 0


def all_appointments(db_file):
    """Return all appointments for the staff interface."""
    return query_all(db_file, "SELECT * FROM appointments ORDER BY appointment_id")


def appointments_by_status(db_file):
    """Return how many appointments have each status."""
    sql = (
        "SELECT status, COUNT(*) AS appointments "
        "FROM appointments GROUP BY status ORDER BY status"
    )
    return query_all(db_file, sql)


def restock(db_file, name, stock):
    """Set how many of one product are in stock."""
    change(db_file, "UPDATE products SET stock = ? WHERE name = ?", (stock, name))


def reset_database(db_file):
    """Delete all three tables, then build them again from schema.sql."""
    conn = sqlite3.connect(db_file)
    conn.execute("DROP TABLE IF EXISTS change_appointment")
    conn.execute("DROP TABLE IF EXISTS products")
    conn.execute("DROP TABLE IF EXISTS appointments")
    conn.commit()
    conn.close()
    create_tables(db_file)
