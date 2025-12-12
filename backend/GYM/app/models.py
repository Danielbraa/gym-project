from . import db
from datetime import datetime
from datetime import date, timedelta
from werkzeug.security import generate_password_hash, check_password_hash

# =========================================================
# MODELO DE USUARIOS
# =========================================================
class User(db.Model):
    __tablename__ = "users"

    id = db.Column(db.Integer, primary_key=True)

    dni = db.Column(db.String(20), unique=True, nullable=False, index=True)
    first_name = db.Column(db.String(80), nullable=False)
    last_name = db.Column(db.String(80), nullable=False)

    email = db.Column(db.String(120), unique=True, nullable=False, index=True)
    phone = db.Column(db.String(30), nullable=True)

    role = db.Column(db.String(20), nullable=False, default="client")
    password = db.Column(db.String(255), nullable=False)

    created_at = db.Column(db.DateTime, default=datetime.utcnow)

    # Relaciones (déjalas tal como las tienes)
    subscriptions = db.relationship("Subscription", backref="user", lazy=True)
    reservations = db.relationship("Reservation", backref="user", lazy=True)
    payments = db.relationship("Payment", backref="user", lazy=True)
    modifications = db.relationship("ModificationLog", backref="user", lazy=True)

    def set_password(self, raw_password: str):
        self.password = generate_password_hash(raw_password)

    def check_password(self, raw_password: str) -> bool:
        return check_password_hash(self.password, raw_password)


# =========================================================
# MODELO DE CLASES DEL GIMNASIO
# =========================================================
class Class(db.Model):
    __tablename__ = "classes"

    id = db.Column(db.Integer, primary_key=True)
    name = db.Column(db.String(120), nullable=False)
    schedule = db.Column(db.String(120), nullable=False)
    capacity = db.Column(db.Integer, nullable=False)
    created_at = db.Column(db.DateTime, default=datetime.utcnow)

    reservations = db.relationship("Reservation", backref="class_ref", lazy=True)


# =========================================================
# RESERVAS DE CLASE
# =========================================================
class Reservation(db.Model):
    __tablename__ = "reservations"

    id = db.Column(db.Integer, primary_key=True)
    user_id = db.Column(db.Integer, db.ForeignKey("users.id"), nullable=False)
    class_id = db.Column(db.Integer, db.ForeignKey("classes.id"), nullable=False)
    created_at = db.Column(db.DateTime, default=datetime.utcnow)

    # Restricción opcional: evitar doble reserva de la misma clase
    __table_args__ = (
        db.UniqueConstraint("user_id", "class_id", name="uq_user_class"),
    )


# =========================================================
# SUSCRIPCIONES
# =========================================================
class Subscription(db.Model):
    __tablename__ = "subscriptions"

    id = db.Column(db.Integer, primary_key=True)

    # Tipo de plan: mensual, anual, etc.
    type = db.Column(db.String(120), nullable=False)

    # Estado de la suscripción
    # PENDING: creada pero aún no confirmada/pagada
    # ACTIVE: vigente
    # EXPIRED: vencida
    # CANCELED: cancelada
    status = db.Column(db.String(20), nullable=False, default="PENDING")

    # Renovación automática
    auto_renew = db.Column(db.Boolean, nullable=False, default=False)

    # Vigencia
    start_date = db.Column(db.Date, nullable=True)
    end_date = db.Column(db.Date, nullable=True)

    user_id = db.Column(db.Integer, db.ForeignKey("users.id"), nullable=False)
    created_at = db.Column(db.DateTime, default=datetime.utcnow)

    # ---------- Métodos (lógica base) ----------
    def activate(self, days: int):
        """Activa la suscripción por X días."""
        today = date.today()
        self.start_date = today
        self.end_date = today + timedelta(days=int(days))
        self.status = "ACTIVE"

    def is_active(self) -> bool:
        """True si está activa y aún vigente."""
        if self.status != "ACTIVE" or not self.end_date:
            return False
        return date.today() <= self.end_date

    def refresh_status(self):
        """Si ya venció, pasa a EXPIRED."""
        if self.status == "ACTIVE" and self.end_date and date.today() > self.end_date:
            self.status = "EXPIRED"
    
    def days_for_type(self) -> int:
        return 365 if (self.type or "").lower() == "anual" else 30

    def renew_extend(self, days: int):
        """Renueva extendiendo desde end_date si aún tenía fecha; si no, desde hoy."""
        base = self.end_date if self.end_date and self.end_date >= date.today() else date.today()
        self.start_date = date.today()
        self.end_date = base + timedelta(days=int(days))
        self.status = "ACTIVE"
    


# =========================================================
# PAGOS
# =========================================================
class Payment(db.Model):
    __tablename__ = "payments"

    id = db.Column(db.Integer, primary_key=True)
    amount = db.Column(db.Float, nullable=False)
    currency = db.Column(db.String(10), nullable=False, default="USD")

    # PENDING / PAID / FAILED
    status = db.Column(db.String(50), nullable=False)

    provider = db.Column(db.String(50), nullable=False)  # stripe, manual, yape, etc.

    user_id = db.Column(db.Integer, db.ForeignKey("users.id"), nullable=False)

    # 🔗 NUEVO: relación con suscripción
    subscription_id = db.Column(
        db.Integer,
        db.ForeignKey("subscriptions.id"),
        nullable=False
    )

    created_at = db.Column(db.DateTime, default=datetime.utcnow)

    __table_args__ = (
        db.Index("idx_payment_status", "status"),
    )



# =========================================================
# LOGS DE MODIFICACIONES (AUDITORÍA)
# =========================================================
class ModificationLog(db.Model):
    __tablename__ = "modifications_log"

    id = db.Column(db.Integer, primary_key=True)
    user_id = db.Column(db.Integer, db.ForeignKey("users.id"), nullable=False)

    field = db.Column(db.String(120), nullable=False)
    old_value = db.Column(db.String(255))
    new_value = db.Column(db.String(255))

    modified_at = db.Column(db.DateTime, default=datetime.utcnow)
    modified_by = db.Column(db.String(120), nullable=False)  # admin, sistema, etc.
