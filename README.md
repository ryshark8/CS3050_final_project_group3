# Pac-Man
A recreation of the classic Pac-Man arcade game, built in python with the Arcade library. This is group 3's final project for CS: 3050 Software Engineering.

## Features
- Arcade accurate movement: Pac-Man continues to move the direction that he is heading and you can press a key to turn before you reach an intersection.
- The four Ghosts have their own personalities: Blinky, Inky, Pinky, and Clyde each have their own chase behavior and they spawn from the ghost jail.
- Tile based maze with wall collisions, pellets, power pellets and fruits.

## Installation
```bash
git clone https://github.com/ryshark8/CS3050_final_project_group3
cd CS3050_final_project_group3

python3 -m venv .venv
source .venv/bin/activate
```

## Requirements
This game requires `Python 3.12+`

Insofar there is only one required dependency `pyarcade` which can be installed as such:
```commandline
pip[3] install arcade
```

>Note:
Some of this program relies on the built-in utility `Path` if you have a path issue
check there first

## Running the program
In the project directory you can run `main.py` from an IDE or from a terminal you can run:
```commandline
python3 main.py
```

## Controls

| Key         | Action              |
| ----------- | ------------------- |
| Up arrow    | Moves Pac-Man up    |
| Down arrow  | Moves Pac-Man down  |
| Left arrow  | Moves Pac-Man left  |
| Right arrow | Moves Pac-Man right |
| Enter       | Starts the game     |
## The Team
- Rylee Sharkee
- Sadie Ellwood
- Ross Wade