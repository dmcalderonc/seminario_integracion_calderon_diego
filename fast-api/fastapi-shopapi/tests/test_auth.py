# tests/test_auth.py
def _register(client, username="ana", email="ana@test.com", password="clave12345"):
    return client.post(
        "/api/auth/register/",
        json={
            "username": username,
            "email": email,
            "password": password,
            "password2": password,
        },
    )


def test_register_devuelve_tokens(client):
    response = _register(client)
    assert response.status_code == 201
    body = response.json()
    assert body["username"] == "ana"
    assert "access" in body and "refresh" in body


def test_register_username_duplicado(client):
    _register(client)
    response = _register(client, email="otra@test.com")
    assert response.status_code == 400
    assert response.json() == {"username": ["This username is already taken."]}


def test_register_email_duplicado(client):
    _register(client)
    response = _register(client, username="otra")
    assert response.status_code == 400
    assert response.json() == {"email": ["This email is already registered."]}


def test_register_passwords_distintas(client):
    response = client.post(
        "/api/auth/register/",
        json={
            "username": "bob",
            "email": "bob@test.com",
            "password": "clave12345",
            "password2": "otraclave",
        },
    )
    assert response.status_code == 400
    assert response.json() == {"password2": ["Passwords do not match."]}


def test_login_correcto(client):
    _register(client)
    response = client.post("/api/auth/login/", json={"username": "ana", "password": "clave12345"})
    assert response.status_code == 200
    assert response.json()["username"] == "ana"


def test_login_password_incorrecta(client):
    _register(client)
    response = client.post("/api/auth/login/", json={"username": "ana", "password": "incorrecta"})
    assert response.status_code == 401
    assert response.json() == {"detail": "Invalid username or password."}


def test_login_usuario_inexistente(client):
    response = client.post("/api/auth/login/", json={"username": "nadie", "password": "x"})
    assert response.status_code == 401
    assert response.json() == {"detail": "Invalid username or password."}



# tests/test_auth.py — se añade al final del archivo de la página 6
def test_me_requiere_token_valido(client):
    _register(client)
    login = client.post("/api/auth/login/", json={"username": "ana", "password": "clave12345"})
    access = login.json()["access"]
    response = client.get("/api/auth/me/", headers={"Authorization": f"Bearer {access}"})
    assert response.status_code == 200
    assert response.json()["username"] == "ana"


def test_me_sin_token_falla(client):
    response = client.get("/api/auth/me/")
    assert response.status_code in (401, 403)


def test_refresh_rota_el_token_y_blacklistea_el_anterior(client):
    _register(client)
    login = client.post("/api/auth/login/", json={"username": "ana", "password": "clave12345"})
    refresh = login.json()["refresh"]

    primero = client.post("/api/auth/token/refresh/", json={"refresh": refresh})
    assert primero.status_code == 200
    assert "access" in primero.json()

    reuso = client.post("/api/auth/token/refresh/", json={"refresh": refresh})
    assert reuso.status_code == 401
    assert reuso.json() == {"detail": "Token is invalid or expired."}


def test_verify_token_valido_e_invalido(client):
    _register(client)
    login = client.post("/api/auth/login/", json={"username": "ana", "password": "clave12345"})
    access = login.json()["access"]

    ok = client.post("/api/auth/token/verify/", json={"token": access})
    assert ok.status_code == 200
    assert ok.json() == {}

    mal = client.post("/api/auth/token/verify/", json={"token": "no-es-un-jwt"})
    assert mal.status_code == 401


def test_logout_requiere_refresh(client):
    _register(client)
    login = client.post("/api/auth/login/", json={"username": "ana", "password": "clave12345"})
    access = login.json()["access"]

    sin_refresh = client.post(
        "/api/auth/logout/",
        json={},
        headers={"Authorization": f"Bearer {access}"},
    )
    assert sin_refresh.status_code == 400
    assert sin_refresh.json() == {"error": "Refresh token is required."}


def test_logout_exitoso_y_reuso_falla(client):
    _register(client)
    login = client.post("/api/auth/login/", json={"username": "ana", "password": "clave12345"})
    access = login.json()["access"]
    refresh = login.json()["refresh"]

    ok = client.post(
        "/api/auth/logout/",
        json={"refresh": refresh},
        headers={"Authorization": f"Bearer {access}"},
    )
    assert ok.status_code == 200
    assert ok.json() == {"message": "Session closed successfully."}

    reuso = client.post(
        "/api/auth/logout/",
        json={"refresh": refresh},
        headers={"Authorization": f"Bearer {access}"},
    )
    assert reuso.status_code == 400
    assert reuso.json() == {"error": "Token is invalid or expired."}


def test_me_rechaza_refresh_token(client):
    reg = _register(client).json()
    response = client.get("/api/auth/me/", headers={"Authorization": f"Bearer {reg['refresh']}"})
    assert response.status_code == 401


def test_usuario_inactivo_rechazado_en_login_me_y_refresh(client, db_session):
    from app.infrastructure.persistence.user_repository_impl import SqlAlchemyUserRepository

    reg = _register(client).json()
    repo = SqlAlchemyUserRepository(db_session)
    usuario = repo.get_by_username("ana")
    assert usuario is not None
    usuario.is_active = False
    repo.update(usuario)

    assert (
        client.post("/api/auth/login/", json={"username": "ana", "password": "clave12345"}).status_code
        == 401
    )
    assert (
        client.get("/api/auth/me/", headers={"Authorization": f"Bearer {reg['access']}"}).status_code
        == 401
    )
    assert (
        client.post("/api/auth/token/refresh/", json={"refresh": reg["refresh"]}).status_code == 401
    )


def test_logout_sin_body_devuelve_400(client):
    reg = _register(client).json()
    response = client.post(
        "/api/auth/logout/",
        headers={"Authorization": f"Bearer {reg['access']}"},
    )
    assert response.status_code == 400
    assert response.json() == {"error": "Refresh token is required."}


def test_logout_rechaza_access_token_y_token_de_otro_usuario(client):
    ana = _register(client, username="ana", email="ana@test.com").json()
    bob = _register(client, username="bob", email="bob@test.com").json()

    con_access = client.post(
        "/api/auth/logout/",
        json={"refresh": ana["access"]},
        headers={"Authorization": f"Bearer {ana['access']}"},
    )
    assert con_access.status_code == 400
    assert con_access.json() == {"error": "Token is invalid or expired."}

    ajeno = client.post(
        "/api/auth/logout/",
        json={"refresh": bob["refresh"]},
        headers={"Authorization": f"Bearer {ana['access']}"},
    )
    assert ajeno.status_code == 400
    assert ajeno.json() == {"error": "Token is invalid or expired."}

    bob_refresh = client.post("/api/auth/token/refresh/", json={"refresh": bob["refresh"]})
    assert bob_refresh.status_code == 200


def test_register_username_vacio_o_espacios_falla(client):
    response = _register(client, username="   ", email="blank@test.com")
    assert response.status_code == 422