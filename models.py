from sqlalchemy.orm import backref
from extensions import db


class Projekt(db.Model):
    __tablename__ = "projekti"

    id = db.Column(db.Integer, primary_key=True)
    naziv = db.Column(db.String(100), nullable=False)
    klijent = db.Column(db.String(100), nullable=True)

    test_slucajevi = db.relationship("TestSlucaj", backref="projekt", lazy=True)
    bugovi = db.relationship("Bug", backref="projekt", lazy=True)

    def to_dict(self):
        return {
            "id": self.id,
            "naziv": self.naziv,
            "klijent": self.klijent
        }


class Tester(db.Model):
    __tablename__ = "testeri"

    id = db.Column(db.Integer, primary_key=True)
    ime = db.Column(db.String(30), nullable=False)
    prezime = db.Column(db.String(30), nullable=False)
    razina = db.Column(db.String(20), nullable=True)  # npr. Junior, Medior, Senior

    bugovi = db.relationship("Bug", backref="tester", lazy=True)

    def to_dict(self):
        return {
            "id": self.id,
            "ime": self.ime,
            "prezime": self.prezime,
            "razina": self.razina
        }


class TestSlucaj(db.Model):
    __tablename__ = "test_slucajevi"

    id = db.Column(db.Integer, primary_key=True)
    naziv_modula = db.Column(db.String(100), nullable=False)
    opis = db.Column(db.String(255), nullable=True)

    projekt_id = db.Column(db.Integer, db.ForeignKey("projekti.id"), nullable=False)

    def to_dict(self):
        return {
            "id": self.id,
            "naziv_modula": self.naziv_modula,
            "opis": self.opis,
            "projekt_id": self.projekt_id,
            "projekt_naziv": self.projekt.naziv if self.projekt else ""
        }


class Bug(db.Model):
    __tablename__ = "bugovi"

    id = db.Column(db.Integer, primary_key=True)
    naslov = db.Column(db.String(100), nullable=False)
    opis = db.Column(db.Text, nullable=True)
    status = db.Column(db.String(20), nullable=False, default="Otvoren")  # Otvoren, U izradi, Riješen

    projekt_id = db.Column(db.Integer, db.ForeignKey("projekti.id"), nullable=False)
    tester_id = db.Column(db.Integer, db.ForeignKey("testeri.id"), nullable=True)

    def to_dict(self):
        return {
            "id": self.id,
            "naslov": self.naslov,
            "opis": self.opis,
            "status": self.status,
            "projekt_id": self.projekt_id,
            "projekt_naziv": self.projekt.naziv if self.projekt else "",
            "tester_id": self.tester_id,
            "tester_ime_prezime": f"{self.tester.ime} {self.tester.prezime}" if self.tester else "Nije dodijeljeno"
        }