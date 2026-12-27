# If "pip install mysqlclient" fails on your PC, run "pip install pymysql"
# and the lines below will make Django use PyMySQL instead.
try:
    import MySQLdb  # noqa: F401
except ImportError:
    try:
        import pymysql
        pymysql.version_info = (2, 2, 1, "final", 0)
        pymysql.install_as_MySQLdb()
    except ImportError:
        pass
