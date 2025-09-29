import json
from flask import Flask,render_template,request,redirect,flash,url_for


def loadClubs():
    with open('clubs.json') as c:
         listOfClubs = json.load(c)['clubs']
         return listOfClubs


def loadCompetitions():
    with open('competitions.json') as comps:
         listOfCompetitions = json.load(comps)['competitions']
         return listOfCompetitions


def updateCompetitionsJSON(competitions):
    with open('competitions.json', 'r') as comps:
        old_competitions = json.load(comps)['competitions']
    old_competitions.extend(competitions)
    with open('competitions.json', 'w') as comps:
        json.dump({'competitions': old_competitions}, comps)

def updateClubsJSON(clubs):
    with open('clubs.json', 'r') as c:
        old_clubs = json.load(c)['clubs']
    old_clubs.extend(clubs)
    with open('clubs.json', 'w') as c:
        json.dump({'clubs': old_clubs}, c)


app = Flask(__name__)
app.secret_key = 'something_special'

competitions = loadCompetitions()
clubs = loadClubs()

@app.route('/')
def index():
    return render_template('index.html')

@app.route('/showSummary',methods=['POST'])
@app.route('/showSummary', methods=['POST'])
def showSummary():
    club = next((club for club in clubs if club['email'] == request.form['email']), None)
    if club is None:
        flash("Email invalide - veuillez réessayer")
        return redirect(url_for('index'))
    return render_template('welcome.html', club=club, competitions=competitions)


@app.route('/book/<competition>/<club>')
def book(competition,club):
    foundClub = [c for c in clubs if c['name'] == club][0]
    foundCompetition = [c for c in competitions if c['name'] == competition][0]
    if foundClub and foundCompetition:
        return render_template('booking.html',club=foundClub,competition=foundCompetition)
    else:
        flash("Something went wrong-please try again")
        return render_template('welcome.html', club=club, competitions=competitions)


# Assuming that the 'clubs.json' file has a 'numberOfPlacesReserved' key for each club

@app.route('/purchasePlaces', methods=['POST'])
def purchasePlaces():
    competition = [c for c in competitions if c['name'] == request.form['competition']][0]
    club = [c for c in clubs if c['name'] == request.form['club']][0]
    placesRequired = int(request.form['places'])

    if placesRequired > int(competition['numberOfPlaces']):
        flash("Erreur : pas assez de places disponibles")
        return render_template('welcome.html', club=club, competitions=competitions)

    competition['numberOfPlaces'] = int(competition['numberOfPlaces']) - placesRequired
    flash('Great - booking complete!')
    return render_template('welcome.html', club=club, competitions=competitions)

        if placesRequired > 12:
        flash("Erreur : vous ne pouvez pas réserver plus de 12 places pour une compétition")
        return render_template('welcome.html', club=club, competitions=competitions)




# TODO: Add route for points display


@app.route('/logout')
def logout():
    return redirect(url_for('index'))


if __name__ == "__main__":
    app.run(debug=True)