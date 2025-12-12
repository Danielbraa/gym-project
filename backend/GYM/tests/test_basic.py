from app import create_app, db
import pytest

@pytest.fixture
def client():
    app = create_app()
    app.config['TESTING'] = True
    app.config['SQLALCHEMY_DATABASE_URI'] = 'sqlite:///:memory:'
    with app.test_client() as c:
        with app.app_context():
            db.create_all()
        yield c

def test_index(client):
    rv = client.get('/')
    assert rv.status_code == 200
    assert b'Catálogo de Clases' in rv.data
