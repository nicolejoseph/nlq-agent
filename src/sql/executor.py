
def execute_query(conn, sql):
    """
    Execute validated read-only SQL and return the results as a list of dictionaries.
    """
    cursor = conn.execute(sql)

    rows = cursor.fetchall()

    return [
        dict(row)
        for row in rows
    ]
