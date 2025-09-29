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
    competition_name = request.form['competition']
    club_name = request.form['club']
    placesRequired = int(request.form['places'])

    found_competition = next((c for c in competitions if c['name'] == competition_name), None)
    found_club = next((c for c in clubs if c['name'] == club_name), None)

    if found_competition and found_club:
        # Check if the club has enough points to purchase the required number of places
        if int(found_club['points']) >= placesRequired:
            # Check if the club has already reserved more than 12 places in the competition
            if int(found_club.get('numberOfPlacesReserved', 0)) + placesRequired <= 12:
                # Reduce the number of places available in the competition
                found_competition['numberOfPlaces'] = int(found_competition['numberOfPlaces']) - placesRequired
                
                # Reduce the number of points of the club
                found_club['points'] = int(found_club['points']) - placesRequired
                
                # Increment the number of places reserved by the club
                found_club['numberOfPlacesReserved'] = int(found_club.get('numberOfPlacesReserved', 0)) + placesRequired
                
                # Update the JSON files with the modifications
                updateCompetitionsJSON(competitions)
                updateClubsJSON(clubs)

                return render_template('welcome.html', club=found_club, competitions=competitions, updated_competition=found_competition)
            else:
                flash('The club has already reserved the maximum number of places (12) for this competition')
                return render_template('welcome.html', club=found_club, competitions=competitions)
        else:
            flash('The club does not have enough points to purchase the required number of places')
            return render_template('welcome.html', club=found_club, competitions=competitions)
    else:
        flash('Competition or club not found')
        return render_template('welcome.html', club=None, competitions=competitions)


# TODO: Add route for points display


@app.route('/logout')
def logout():
    return redirect(url_for('index'))


if __name__ == "__main__":
    app.run(debug=True)