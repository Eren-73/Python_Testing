import json
from flask import Flask,render_template,request,redirect,flash,url_for,session
from datetime  import datetime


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
def book(competition, club):
    foundClub = next((c for c in clubs if c['name'] == club), None)
    foundCompetition = next((c for c in competitions if c['name'] == competition), None)
    if foundClub and foundCompetition:
        return render_template('booking.html', club=foundClub, competition=foundCompetition)
    else:
        flash("Something went wrong - please try again")
        return render_template('welcome.html', club=foundClub, competitions=competitions)



# Assuming that the 'clubs.json' file has a 'numberOfPlacesReserved' key for each club

@app.route('/purchasePlaces', methods=['POST'])
def purchasePlaces():
    competition_name = request.form['competition']
    club_name = request.form['club']

    # ✅ Validation de la saisie utilisateur
    try:
        placesRequired = int(request.form['places'])
        if placesRequired <= 0:
            flash("Erreur : nombre de places invalide")
            found_club = next((c for c in clubs if c['name'] == club_name), None)
            return render_template('welcome.html', club=found_club, competitions=competitions)
    except ValueError:
        flash("Erreur : saisie invalide")
        found_club = next((c for c in clubs if c['name'] == club_name), None)
        return render_template('welcome.html', club=found_club, competitions=competitions)

    found_competition = next((c for c in competitions if c['name'] == competition_name), None)
    found_club = next((c for c in clubs if c['name'] == club_name), None)

    if found_competition and found_club:
        # Vérifier si la compétition n'est pas déjà terminée
        competition_date = datetime.strptime(found_competition['date'], "%Y-%m-%d %H:%M:%S")
        if competition_date < datetime.now():
            flash("Erreur : cette compétition est déjà terminée")
            return render_template('welcome.html', club=found_club, competitions=competitions)

        # Vérifier si le club a assez de points pour réserver
        if placesRequired > int(found_club['points']):
            flash("Erreur : pas assez de points pour réserver ces places")
            return render_template('welcome.html', club=found_club, competitions=competitions)

        # Vérifier si le club ne dépasse pas 12 réservations
        if int(found_club.get('numberOfPlacesReserved', 0)) + placesRequired <= 12:
            # Vérifier si la compétition a assez de places
            if placesRequired > int(found_competition['numberOfPlaces']):
                flash("Erreur : pas assez de places disponibles dans cette compétition")
                return render_template('welcome.html', club=found_club, competitions=competitions)

            # Mise à jour du nombre de places dans la compétition
            found_competition['numberOfPlaces'] = int(found_competition['numberOfPlaces']) - placesRequired

            # Mise à jour des points du club
            found_club['points'] = int(found_club['points']) - placesRequired

            # Mise à jour du nombre de places réservées par le club
            found_club['numberOfPlacesReserved'] = int(found_club.get('numberOfPlacesReserved', 0)) + placesRequired

            # Sauvegarde dans les JSON (si tu as les fonctions updateCompetitionsJSON et updateClubsJSON)
            updateCompetitionsJSON(competitions)
            updateClubsJSON(clubs)

            flash("Great - booking complete!")
            return render_template('welcome.html', club=found_club, competitions=competitions, updated_competition=found_competition)
        else:
            flash('Erreur : ce club a déjà réservé le maximum de 12 places pour cette compétition')
            return render_template('welcome.html', club=found_club, competitions=competitions)
    else:
        flash('Erreur : compétition ou club introuvable')
        return render_template('welcome.html', club=None, competitions=competitions)

@app.route('/points')
def points():
    return render_template('points.html', clubs=clubs)
      
    

# TODO: Add route for points display


@app.route('/logout')
def logout():
    session.clear()
    return redirect(url_for('index'))


if __name__ == "__main__":
    app.run(debug=True)