import psycopg2


def create_db_scheme(conn):
    with conn.cursor() as cur:
        cur.execute('''
            CREATE TABLE client(
                id SERIAL PRIMARY KEY,
                name VARCHAR(40) NOT NULL,
                last_name VARCHAR(40),
                email VARCHAR(40)
            );
        ''')

        cur.execute('''
            CREATE TABLE phone(
                id SERIAL PRIMARY KEY,
                phone_number VARCHAR(20),
                client_id INTEGER NOT NULL REFERENCES client(id)
            );
        ''')


def add_client(conn, name: str, last_name: str, email: str, phones=None):
    with conn.cursor() as cur:
        cur.execute('INSERT INTO client(name, last_name, email) VALUES(%s, %s, %s) RETURNING id;',
                    (name, last_name, email))
        client_id = cur.fetchone()
        print(client_id)
        if phones:
            for phone in phones:
                add_phone(conn, phone, client_id)


def add_phone(conn, phone: str, client_id: int):
    with conn.cursor() as cur:
        cur.execute('INSERT INTO phone(phone_number, client_id) VALUES(%s, %s) RETURNING phone_number, client_id;',
                    (phone, client_id))
        print(cur.fetchone())


def update_client(conn, client_id: int, name: str = None, last_name: str = None, email: str = None, phones=None):
    with conn.cursor() as cur:
        if name:
            cur.execute('UPDATE client SET name=%s WHERE id=%s;', (name, client_id))
        if last_name:
            cur.execute('UPDATE client SET last_name=%s WHERE id=%s;', (last_name, client_id))
        if email:
            cur.execute('UPDATE client SET email=%s WHERE id=%s;', (email, client_id))
        if phones:
            for phone in phones:
                add_phone(conn, phone, client_id)
        cur.execute('SELECT * FROM client;')
        print(cur.fetchall())


def delete_phone(conn, phone: str, client_id: int):
    with conn.cursor() as cur:
        cur.execute('DELETE FROM phone WHERE phone_number=%s AND client_id=%s;', (phone, client_id))
        cur.execute('SELECT * FROM client;')
        print(cur.fetchone())


def delete_client(conn, client_id: int):
    with conn.cursor() as cur:
        cur.execute('DELETE FROM phone WHERE client_id=%s;', (client_id,))
        cur.execute('DELETE FROM client WHERE id=%s;', (client_id,))
        cur.execute('SELECT * FROM client c JOIN phone p ON c.id = p.client_id;')
        print(cur.fetchall())


def find_client(conn, name: str = None, last_name: str = None, email: str = None, phone: str = None):
    with conn.cursor() as cur:
        if name:
            cur.execute('SELECT * FROM client WHERE name=%s;', (name,))
        if last_name:
            cur.execute('SELECT * FROM client WHERE last_name=%s;', (last_name,))
        if email:
            cur.execute('SELECT * FROM client WHERE email=%s;', (email,))
        if phone:
            cur.execute('SELECT * FROM client c JOIN phone p ON p.client_id=c.id WHERE p.phone_number=%s;', (phone,))
        print(cur.fetchall())


if __name__ == '__main__':
    connection = psycopg2.connect(database='neto_db1', user='postgres', password='mypassword')
    create_db_scheme(connection)
    add_client(connection, 'Anna', 'Annovna', 'ann@ann.com', ['89245648346', '89436572435'])
    add_phone(connection, '89142345685', 1)
    update_client(connection, 1, name='Ana', last_name='Anovna', email='an@yandex.ru')
    delete_phone(connection, '89142345685', 1)
    delete_client(connection, 1)
    find_client(connection, last_name='Anovna')
    connection.commit()
    connection.close()
