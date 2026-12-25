# we are gonna build a rock paper scissors game using flask 
# step 1 
# we import the necessary libraries
from flask import Flask, render_template, request, session, redirect, url_for
import random
import time

app = Flask(__name__)
app.secret_key = "local-development-key"
# step 2
# we create the home route, a route connects a url path to a python function. 
# this is the home route that will render the welcome page, we have four routes in total, the home route, the game route, the new game route and the timeout route.
@app.route("/")
def home():
    return render_template("welcome.html")
# step 3
# we create the game route, this is where the game starts communicating with browser.
@app.route("/game", methods=["GET", "POST"])
def game():
    choices = ["rock", "paper", "scissors"]  #we store the choices in a list insted of ceating three different variables.
    player_name = session.get("player_name", "") #get retrives info from the session.
# get() retrives the value from the session dictionary, if the key is not found it returns the default value you provide, in this case an empty string
    player_choice = ""
    computer_choice = ""
    result = ""

    if request.method == "POST":
        player_choice = request.form.get("choice", "") #refer to the html form.

        if player_choice:
            if session.get("round_complete"): #to check if the round is complete.
                result = session.get("last_result", "")
                player_choice = session.get("last_player_choice", "")
                computer_choice = session.get("last_computer_choice", "")
            else:
                started_at = session.get("round_started", 0)

                if time.time() - started_at > 5:
                    result = "Time's up! You lose."
                    session["losses"] = session.get("losses", 0) + 1
                    session["games"] = session.get("games", 0) + 1
                elif player_choice in choices:
                    computer_choice = random.choice(choices)

                    if player_choice == computer_choice:
                        result = "It's a tie!"
                        session["ties"] = session.get("ties", 0) + 1
                    elif (
                        (player_choice == "rock" and computer_choice == "scissors")
                        or (player_choice == "paper" and computer_choice == "rock")
                        or (player_choice == "scissors" and computer_choice == "paper")
                    ):
                        result = "You win!"
                        session["wins"] = session.get("wins", 0) + 1
                    else:
                        result = "Computer wins!"
                        session["losses"] = session.get("losses", 0) + 1

                    session["games"] = session.get("games", 0) + 1

                session["round_complete"] = True
                session["last_result"] = result
                session["last_player_choice"] = player_choice
                session["last_computer_choice"] = computer_choice
        else:
            player_name = request.form.get("player_name", "").strip()

            if player_name:
                session["player_name"] = player_name
                session.setdefault("games", 0)
                session.setdefault("wins", 0)
                session.setdefault("losses", 0)
                session.setdefault("ties", 0)
                session["round_started"] = time.time()
                session["round_complete"] = False

    return render_template(
        "index.html",
        player_name=player_name,
        player_choice=player_choice,
        computer_choice=computer_choice,
        result=result,
        games=session.get("games", 0),
        wins=session.get("wins", 0),
        losses=session.get("losses", 0),
        ties=session.get("ties", 0),
    )

@app.route("/new-game", methods=["POST"])
def new_game():
    session.clear()
    return redirect(url_for("home"))


@app.route("/timeout")
def timeout():
    player_name = session.get("player_name", "")

    if not player_name:
        return redirect(url_for("home"))

    started_at = session.get("round_started")

    if not session.get("round_complete"):
        if not started_at or time.time() - started_at < 5:
            return redirect(url_for("game"))

        session["losses"] = session.get("losses", 0) + 1
        session["games"] = session.get("games", 0) + 1
        session["round_complete"] = True
        session["last_result"] = "Time's up! You lose."
        session["last_player_choice"] = ""
        session["last_computer_choice"] = ""

    return render_template(
        "index.html",
        player_name=player_name,
        player_choice=session.get("last_player_choice", ""),
        computer_choice=session.get("last_computer_choice", ""),
        result=session.get("last_result", ""),
        games=session.get("games", 0),
        wins=session.get("wins", 0),
        losses=session.get("losses", 0),
        ties=session.get("ties", 0),
    )
if __name__ == "__main__":
    app.run(debug=True) 