
from flask import Flask, request, Response, render_template, redirect, session, url_for
import json
import hashlib
from functools import wraps
import sqlite3
from werkzeug.security import check_password_hash
from datetime import datetime

app = Flask(__name__)

#salainen avain. Ei hyvän tavan mukaista mutta toimii tässä demossa.
app.secret_key = b'\xf5\x18\x8cV\xce\xdd\xfc\x90\xd5\xee\x1b\xbf\xe0\xda\xc5\x87\xc8\xac\xa0\xe9#4"R'


def adminauth(f):
    ''' Tämä decorator hoitaa admin kirjautumisen tarkistamisen ja ohjaa tarvittaessa kirjautumissivulle
    '''
    @wraps(f)
    def decorated(*args, **kwargs):
        if  not "admin" in session:
            return redirect(url_for('kirjautuminen'))
        return f(*args, **kwargs)
    return decorated



def auth(f):
    ''' Tämä decorator hoitaa kirjautumisen tarkistamisen ja ohjaa tarvittaessa kirjautumissivulle
    '''
    @wraps(f)
    def decorated(*args, **kwargs):
        if not 'kirjautunut' in session:
            return redirect(url_for('kirjautuminen'))
        return f(*args, **kwargs)
    return decorated

#hoitaa ulos kirjautumisen

@app.route('/logout', methods=['get'])
def logout():
    session.clear()
    
    try:
        session.pop("kirjautunut")
    except KeyError:
        pass
    try:
        session.pop("admin")
    except KeyError:
        pass

    return redirect(url_for('kirjautuminen'))



#saatu osoitteesta
# https://stackoverflow.com/questions/3300464/how-can-i-get-dict-from-sqlite-query
#antaa kyselyn dictinä
def dict_factory(cursor, row):
    d = {}
    for idx, col in enumerate(cursor.description):
        d[col[0]] = row[idx]
    return d




'''kirjautuminen käyttäjille(työntekijöille) hoidetaan tässä funktiossa'''
@app.route('/',methods=['GET', 'POST'])
def kirjautuminen():
    try:
        con = sqlite3.connect("database.db")
        con.row_factory = dict_factory
        cur = con.cursor()

        #käyttäjä
        kayttaja = request.values.get("kayttaja","").strip()
        #salasana
        salasana = request.values.get("salasana","")

        if request.method == "POST":
            sql = """SELECT userid, username, pass FROM users WHERE UPPER(username) = UPPER(:kayttaja)"""
            cur.execute(sql, {"kayttaja": kayttaja})
            sqlkayttaja = cur.fetchall()
            if check_password_hash(sqlkayttaja[0]['pass'],salasana):
                session.clear()
                session['kirjautunut'] = kayttaja
                session['kayttajaid'] = sqlkayttaja[0]['userid']
                if kayttaja == 'admin':
                    session['admin'] = 'admin'
                    return redirect(url_for('adminvuoro'))
                
                return redirect(url_for('vuoronakyma'))
            else:
                return render_template("jinja.html", virhe="Kirjautuminen epäonnistui")


    except Exception as e:
        print("Error:", e)
        raise

    finally:
        #tämä täytyy tehdä aina lopuksi. Hoituu helpoiten finallylla
        con.close()
    
    
    #palautus jos tullaan sivulle GET metodilla
    return render_template("jinja.html", virhe= "")





@app.route('/vuorot',methods=['GET'])
@auth
def vuoronakyma():
          # ma  ti  ke  to  pe
    mat = [["", "", "", "",""], #8:00 
           ["", "", "", "",""], #9:00
           ["", "", "", "",""], #10:00
           ["", "", "", "",""], #11:00
           ["", "", "", "",""], #12:00
           ["", "", "", "",""], #13:00
           ["", "", "", "",""], #14:00
           ["", "", "", "",""]  #15:00
           ]
    try:
        con = sqlite3.connect("database.db")
        con.row_factory = dict_factory
        cur = con.cursor()

        sql = '''SELECT c.customername, c.homeaddress, j.startdate
                 FROM shifts AS s
                 JOIN jobs AS j
                    ON s.orderid = j.orderid 
                 JOIN customers AS c
                    ON j.customer = c.customerid
                 WHERE s.userid = :kayttajaid'''
        cur.execute(sql, {"kayttajaid": session['kayttajaid']})
        sqlvuorot = cur.fetchall()
        week = ""
        firstdayweek = 49
        #sqlvuorot[0]
        for vuoro in sqlvuorot:
            aloitus = vuoro['startdate']
            print(aloitus)
            try:
                dt = datetime.strptime(aloitus, '%Y-%m-%d %H:%M:%S')
            except:
                dt = datetime.strptime(aloitus, '%Y-%m-%d %H:%M')
            #kovakoodattu että ohjelma näyttää vain viikon 49 vuorot
            #ei ideaalia mutta ei ole nyt aikaa tehdä laajempaa ohjelmaa/kalenteria
            if dt.isocalendar().week != 49:
                pass
            mat[dt.hour - 8][dt.weekday()] = vuoro['homeaddress']
            week = dt.isocalendar().week

    except Exception as e:
            print("Error:", e)
            raise

    finally:
            #tämä täytyy tehdä aina lopuksi. Hoituu helpoiten finallylla
            con.close() 
    return render_template("vuorot.html", matrix = mat, week = week)


#funktio joka tarkistaa onko siivoojalla jo vuoroa
def tarkistapaallekkaisyys(siivooja,aika):
    con = sqlite3.connect("database.db")
    con.row_factory = dict_factory
    cur = con.cursor()

    sql = '''SELECT userid, username FROM users WHERE username = :valittusiivooja'''
    cur.execute(sql, {'valittusiivooja': siivooja})
    sqlsiivoojat = cur.fetchall()
    
    siivoojaid = sqlsiivoojat[0]['userid']
    
    sql = '''SELECT c.customername, c.homeaddress, j.startdate
                     FROM shifts AS s
                     JOIN jobs AS j
                        ON s.orderid = j.orderid 
                     JOIN customers AS c
                        ON j.customer = c.customerid
                     WHERE s.userid = :kayttajaid'''
    cur.execute(sql, {"kayttajaid": siivoojaid})
    sqlvuorot = cur.fetchall()

    for vuoro in sqlvuorot:
        aloitus = vuoro['startdate']
        print(aloitus)
        #vahingossa tuli sekoitettua kahta eri aika formaattia niin tuli
        #tämmöistä nopeaa korjailua
        try:
            dt = datetime.strptime(aloitus, '%Y-%m-%d %H:%M:%S')
        except:
            dt = datetime.strptime(aloitus, '%Y-%m-%d %H:%M')

        try:
            aikadt = datetime.strptime(aika, '%Y-%m-%d %H:%M:%S')
        except:
            aikadt = datetime.strptime(aika, '%Y-%m-%d %H:%M')

        if dt.day == aikadt.day and dt.hour == aikadt.hour:
            return True
    
    return False


#tarkistetaan että keikan aika on välillä 8:00 ja 15:00 
def tarkistaaika(aika):
    
       
    try:
        dt = datetime.strptime(aika, '%Y-%m-%d %H:%M:%S')
    except:
        dt = datetime.strptime(aika, '%Y-%m-%d %H:%M')

    if dt.hour < 16 and dt.hour > 8:
         return True
    
    return False





#voidaan lisätä keikkoja ja asettaa niihin siivooja
@app.route('/lisaavuoro',methods=['GET','POST'])
@adminauth
def adminvuoro():
    try:
        con = sqlite3.connect("database.db")
        con.row_factory = dict_factory
        cur = con.cursor()
        sql = '''SELECT userid, username FROM users'''
        cur.execute(sql)
        sqlsiivoojat = cur.fetchall()
        siivoojat = []
        for siivooja in sqlsiivoojat:
            siivoojat.append(siivooja['username'])
        if request.method == 'POST':
            print("Yritetään lisätä uusi keikka")
            #tarkistetaan että kaikki kentät on täytetty
            asiakas = request.values.get("asiakas","").strip()
            if asiakas == "":
                return render_template("adminvuorot.html", virhe="asiakkaan nimi ei voi olla tyhjä", siivoojat=siivoojat)
            
            osoite = request.values.get("osoite","")
            if osoite == "":
                return render_template("adminvuorot.html", virhe="asiakkaan osoite ei voi olla tyhjä", siivoojat=siivoojat)

            paiva = request.values.get("päivä","")
            if paiva == "":
                return render_template("adminvuorot.html", virhe="keikan päivämäärä ei voi olla tyhjä", siivoojat=siivoojat)
            
            aika = request.values.get("alkuaika","")
            if aika == "":
                return render_template("adminvuorot.html", virhe="keikan aloitusaika ei voi olla tyhjä", siivoojat=siivoojat)

            valittusiivooja = request.values.get("siivooja","")
            if valittusiivooja == "":
                return render_template("adminvuorot.html", virhe="Siivooja pitää olla valittuna", siivoojat=siivoojat)

            #ei pitäisi liitellä merkkijonoja mutta saa tässä tapauksessa toimia
            keikkaaika = paiva + " " + aika

            if not tarkistaaika(keikkaaika):
                return render_template("adminvuorot.html", virhe="ajan täytyy olla välillä 8:00 ja 15:00", siivoojat=siivoojat)

            if tarkistapaallekkaisyys(valittusiivooja, keikkaaika):
                return render_template("adminvuorot.html", virhe="valitulla siivoojalla on jo vuoro tähän aikaan", siivoojat=siivoojat)

            #Tarkistetaan onko tämän niminen asiakas jo olemassa
            sql = '''SELECT * FROM customers WHERE customername = :asiakas'''
            cur.execute(sql, {"asiakas": asiakas})
            sqlasiakas = cur.fetchall()
            if len(sqlasiakas) == 0:
                #luodaan uusi asiakas tietokantaan
                sql = '''BEGIN TRANSACTION;'''
                cur.execute(sql)
                sql = '''INSERT INTO customers (customername, homeaddress) VALUES(:asiakas, :osoite);'''
                cur.execute(sql,{"asiakas": asiakas, "osoite": osoite})
                sql = '''COMMIT;'''
                cur.execute(sql)
            
            #joudutaan hakemaan uudestaan koska saatettiin luoda uusi asiakas ja nyt tarvitaan sen id jonka tietokanta luo
            sql = '''SELECT * FROM customers WHERE customername = :asiakas'''
            cur.execute(sql, {"asiakas": asiakas})
            sqlasiakas = cur.fetchall()

            sql = '''SELECT userid, username FROM users WHERE username = :valittusiivooja'''
            cur.execute(sql, {'valittusiivooja': valittusiivooja})
            sqlsiivoojat = cur.fetchall()

            #luodaan uusi työ tietokantaan
            sql = '''BEGIN TRANSACTION;'''
            cur.execute(sql)
            sql = '''INSERT INTO jobs (startdate, customer) VALUES(:startdate, :asiakas);'''
            cur.execute(sql,{"startdate": keikkaaika, "asiakas": sqlasiakas[0]['customerid']})
            
            #haetaan lisätyn työn id
            #sql = '''SELECT LAST_INSERT_ID();'''
            #cur.execute(sql)
            tyoid = cur.lastrowid
            #tyoid = tyoid["LAST_INSERT_ID()"]
            
            sql = '''INSERT INTO shifts (orderid, userid) VALUES(:tyoid,:siivooja);'''
            cur.execute(sql,{"tyoid": tyoid, "siivooja": sqlsiivoojat[0]['userid']})
            
            #jos kaikki meni putkeen niin tallennetaan kaikki muutokset
            sql = '''COMMIT;'''
            cur.execute(sql)



            
    except Exception as e:
            print("Error:", e)
            raise
    finally:
        #tämä täytyy tehdä aina lopuksi. Hoituu helpoiten finallylla
        con.close() 
    return render_template("adminvuorot.html", virhe="", siivoojat=siivoojat)
    