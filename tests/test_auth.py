def register(client, user="ana_01", pw="Clave1234"):
    return client.post("/register", data={"username": user, "password": pw})


def test_login_exitoso(client):
    register(client)
    r = client.post("/login", data={"username": "ana_01", "password": "Clave1234"})
    assert r.status_code == 302


def test_bloqueo_tras_3_fallos(client):
    register(client)
    for _ in range(3):
        client.post("/login", data={"username": "ana_01", "password": "mala1234"})
    r = client.post("/login", data={"username": "ana_01", "password": "Clave1234"})
    assert "bloqueada" in r.get_data(as_text=True)


def test_ruta_admin_requiere_rol(client):
    register(client)
    client.post("/login", data={"username": "ana_01", "password": "Clave1234"})
    assert client.get("/admin/").status_code == 403


def test_busqueda_con_inyeccion_no_rompe(client):
    register(client)
    client.post("/login", data={"username": "ana_01", "password": "Clave1234"})
    r = client.get("/", query_string={"q": "' OR '1'='1"})
    assert r.status_code == 200
