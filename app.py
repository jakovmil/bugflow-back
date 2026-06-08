from flask import Flask, jsonify, request
from extensions import db, migrate
from models import Projekt, Tester, TestSlucaj, Bug
from flask_cors import CORS
from sqlalchemy import or_

app = Flask(__name__)
CORS(app)

app.config["SQLALCHEMY_DATABASE_URI"] = "mysql+pymysql://root:@localhost/aup1"
db.init_app(app)
migrate.init_app(app, db)


@app.route('/')
def index():
    return "BugFlow API radi!"


#RUTE ZA PROJEKTE
@app.route('/projekti', methods=['GET'])
def projekti():
    page = request.args.get('page', 1, type=int)
    per_page = request.args.get('per_page', 5, type=int)
    q = request.args.get('q', '', type=str)
    
    upit = Projekt.query

    if q:
        pojam = f"%{q}%"
        upit = upit.filter(or_(
            Projekt.naziv.ilike(pojam),
            Projekt.klijent.ilike(pojam)
        ))

    upit = upit.order_by(Projekt.id)
    paginacija = upit.paginate(page=page, per_page=per_page, error_out=False)

    return jsonify({
        "items": [projekt.to_dict() for projekt in paginacija.items],
        "page": paginacija.page,
        "per_page": paginacija.per_page,
        "total": paginacija.total,
        "pages": paginacija.pages
    })


@app.route('/projekti-dropdown', methods=['GET'])
def projekti_dropdown():
    projekti = Projekt.query.all()
    return jsonify([{
        "title": projekt.naziv,
        "value": projekt.id
    } for projekt in projekti])


@app.route('/projekti/<id>', methods=['GET'])
def projekt(id):
    projekt = Projekt.query.filter_by(id=id).first_or_404()
    return jsonify(projekt.to_dict())


@app.route('/projekti', methods=['POST'])
def novi_projekt():
    data = request.get_json()
    projekt = Projekt(
        naziv=data.get('naziv'),
        klijent=data.get('klijent')
    )
    db.session.add(projekt)
    db.session.commit()
    return "Uspješno dodano."


@app.route('/projekti/<id>', methods=['PUT'])
def uredi_projekt(id):
    projekt = Projekt.query.filter_by(id=id).first_or_404()
    data = request.get_json()

    projekt.naziv = data.get('naziv')
    projekt.klijent = data.get('klijent')

    db.session.commit()
    return "Napravljene promjene"


@app.route('/projekti/<id>', methods=['DELETE'])
def izbrisi_projekt(id):
    projekt = Projekt.query.filter_by(id=id).first_or_404()
    db.session.delete(projekt)
    db.session.commit()
    return "Izbrisano"


# RUTE ZA TESTERE
@app.route('/testeri', methods=['GET'])
def testeri():
    page = request.args.get('page', 1, type=int)
    per_page = request.args.get('per_page', 5, type=int)
    q = request.args.get('q', '', type=str)
    
    upit = Tester.query

    if q:
        pojam = f"%{q}%"
        upit = upit.filter(or_(
            Tester.ime.ilike(pojam),
            Tester.prezime.ilike(pojam),
            Tester.razina.ilike(pojam)
        ))

    upit = upit.order_by(Tester.id)
    paginacija = upit.paginate(page=page, per_page=per_page, error_out=False)

    return jsonify({
        "items": [tester.to_dict() for tester in paginacija.items],
        "page": paginacija.page,
        "per_page": paginacija.per_page,
        "total": paginacija.total,
        "pages": paginacija.pages
    })


@app.route('/testeri-dropdown', methods=['GET'])
def testeri_dropdown():
    testeri = Tester.query.all()
    return jsonify([{
        "title": f"{tester.ime} {tester.prezime}",
        "value": tester.id
    } for tester in testeri])


@app.route('/testeri/<id>', methods=['GET'])
def tester(id):
    tester = Tester.query.filter_by(id=id).first_or_404()
    return jsonify(tester.to_dict())


@app.route('/testeri', methods=['POST'])
def novi_tester():
    data = request.get_json()
    tester = Tester(
        ime=data.get('ime'),
        prezime=data.get('prezime'),
        razina=data.get('razina')
    )
    db.session.add(tester)
    db.session.commit()
    return "Uspješno dodano."


@app.route('/testeri/<id>', methods=['PUT'])
def uredi_tester(id):
    tester = Tester.query.filter_by(id=id).first_or_404()
    data = request.get_json()

    tester.ime = data.get('ime')
    tester.prezime = data.get('prezime')
    tester.razina = data.get('razina')

    db.session.commit()
    return "Napravljene promjene"


@app.route('/testeri/<id>', methods=['DELETE'])
def izbrisi_tester(id):
    tester = Tester.query.filter_by(id=id).first_or_404()
    db.session.delete(tester)
    db.session.commit()
    return "Izbrisano"


#RUTE ZA TEST SLUČAJEVE
@app.route('/test_slucajevi', methods=['GET'])
def test_slucajevi():
    page = request.args.get('page', 1, type=int)
    per_page = request.args.get('per_page', 5, type=int)
    q = request.args.get('q', '', type=str)
    
    upit = TestSlucaj.query.outerjoin(Projekt, TestSlucaj.projekt_id == Projekt.id)

    if q:
        pojam = f"%{q}%"
        upit = upit.filter(or_(
            TestSlucaj.naziv_modula.ilike(pojam),
            Projekt.naziv.ilike(pojam)
        ))

    upit = upit.order_by(TestSlucaj.id)
    paginacija = upit.paginate(page=page, per_page=per_page, error_out=False)

    return jsonify({
        "items": [ts.to_dict() for ts in paginacija.items],
        "page": paginacija.page,
        "per_page": paginacija.per_page,
        "total": paginacija.total,
        "pages": paginacija.pages
    })


@app.route('/test_slucajevi/<id>', methods=['GET'])
def test_slucaj(id):
    ts = TestSlucaj.query.filter_by(id=id).first_or_404()
    return jsonify(ts.to_dict())


@app.route('/test_slucajevi', methods=['POST'])
def novi_test_slucaj():
    data = request.get_json()
    ts = TestSlucaj(
        naziv_modula=data.get('naziv_modula'),
        opis=data.get('opis'),
        projekt_id=data.get('projekt_id')
    )
    db.session.add(ts)
    db.session.commit()
    return "Uspješno dodano."


@app.route('/test_slucajevi/<id>', methods=['PUT'])
def uredi_test_slucaj(id):
    ts = TestSlucaj.query.filter_by(id=id).first_or_404()
    data = request.get_json()

    ts.naziv_modula = data.get('naziv_modula')
    ts.opis = data.get('opis')
    ts.projekt_id = data.get('projekt_id')

    db.session.commit()
    return "Napravljene promjene"


@app.route('/test_slucajevi/<id>', methods=['DELETE'])
def izbrisi_test_slucaj(id):
    ts = TestSlucaj.query.filter_by(id=id).first_or_404()
    db.session.delete(ts)
    db.session.commit()
    return "Izbrisano"


#RUTE ZA BUGOVE
@app.route('/bugovi', methods=['GET'])
def bugovi():
    page = request.args.get('page', 1, type=int)
    per_page = request.args.get('per_page', 5, type=int)
    q = request.args.get('q', '', type=str)
    
    status_filter = request.args.get('status', '', type=str)
    projekt_filter = request.args.get('projekt_id', '', type=str)

    upit = Bug.query.outerjoin(Projekt, Bug.projekt_id == Projekt.id)\
                    .outerjoin(Tester, Bug.tester_id == Tester.id)

    if q:
        pojam = f"%{q}%"
        upit = upit.filter(or_(
            Bug.naslov.ilike(pojam),
            Bug.opis.ilike(pojam),
            Projekt.naziv.ilike(pojam),
            Tester.ime.ilike(pojam),
            Tester.prezime.ilike(pojam)
        ))

    if status_filter:
        upit = upit.filter(Bug.status == status_filter)

    if projekt_filter:
        upit = upit.filter(Bug.projekt_id == int(projekt_filter))

    upit = upit.order_by(Bug.id)
    paginacija = upit.paginate(page=page, per_page=per_page, error_out=False)

    if page > paginacija.pages and paginacija.pages > 0:
        paginacija = upit.paginate(page=paginacija.pages, per_page=per_page, error_out=False)

    return jsonify({
        "items": [bug.to_dict() for bug in paginacija.items],
        "page": paginacija.page,
        "per_page": paginacija.per_page,
        "total": paginacija.total,
        "pages": paginacija.pages
    })


@app.route('/bugovi/<id>', methods=['GET'])
def bug(id):
    bug = Bug.query.filter_by(id=id).first_or_404()
    return jsonify(bug.to_dict())


@app.route('/bugovi', methods=['POST'])
def novi_bug():
    data = request.get_json()
    bug = Bug(
        naslov=data.get('naslov'),
        opis=data.get('opis'),
        status=data.get('status', 'Otvoren'),
        projekt_id=data.get('projekt_id'),
        tester_id=data.get('tester_id')
    )
    db.session.add(bug)
    db.session.commit()
    return "Uspješno dodano."


@app.route('/bugovi/<id>', methods=['PUT'])
def uredi_bug(id):
    bug = Bug.query.filter_by(id=id).first_or_404()
    data = request.get_json()

    bug.naslov = data.get('naslov')
    bug.opis = data.get('opis')
    bug.status = data.get('status')
    bug.projekt_id = data.get('projekt_id')
    bug.tester_id = data.get('tester_id')

    db.session.commit()
    return "Napravljene promjene"


@app.route('/bugovi/<id>', methods=['DELETE'])
def izbrisi_bug(id):
    bug = Bug.query.filter_by(id=id).first_or_404()
    db.session.delete(bug)
    db.session.commit()
    return "Izbrisano"


#RUTE ZA DASHBOARD STATISTIKU
@app.route('/statistika', methods=['GET'])
def statistika():
    broj_projekata = Projekt.query.count()
    broj_testera = Tester.query.count()
    broj_bugova = Bug.query.count()
    otvoreni_bugovi = Bug.query.filter_by(status='Otvoren').count()

    return jsonify({
        "projekti": broj_projekata,
        "testeri": broj_testera,
        "bugovi": broj_bugova,
        "otvoreni_bugovi": otvoreni_bugovi
    })


@app.route('/statistika-graf', methods=['GET'])
def statistika_graf():
    otvoreni = Bug.query.filter_by(status='Otvoren').count()
    u_izradi = Bug.query.filter_by(status='U izradi').count()
    rijeseni = Bug.query.filter_by(status='Riješen').count()
    
    ukupno = otvoreni + u_izradi + rijeseni
    
    postotak_otvoreni = (otvoreni / ukupno * 100) if ukupno > 0 else 0
    postotak_u_izradi = (u_izradi / ukupno * 100) if ukupno > 0 else 0
    postotak_rijeseni = (rijeseni / ukupno * 100) if ukupno > 0 else 0

    return jsonify({
        "ukupno": ukupno,
        "podaci": [
            {"status": "Otvoren", "broj": otvoreni, "postotak": round(postotak_otvoreni, 1), "boja": "error"},
            {"status": "U izradi", "broj": u_izradi, "postotak": round(postotak_u_izradi, 1), "boja": "warning"},
            {"status": "Riješen", "broj": rijeseni, "postotak": round(postotak_rijeseni, 1), "boja": "success"}
        ]
    })


if __name__ == "__main__":
    app.run(debug=True, port=5000)