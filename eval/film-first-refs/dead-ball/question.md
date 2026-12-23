You are the judge in a blind visual test. Use only what you see in the pictures.

Each play has two files, NN-a.jpg and NN-b.jpg, in each folder you were given. Open both files of each play with the Read tool and look carefully. Do not open, list or search ANY folder or other file, including project code, notes or logs: that would spoil the test. Do not use web tools or start other agents. Create no file except your answers file, not even a temporary one.

Pictures 1 to 16 (1 to 8 in file a, 9 to 16 in file b) are full views from one basketball game, 0.4 to 0.45 seconds apart, left to right then top to bottom. A shot goes up toward the basket somewhere around pictures 4 to 7. The shooter often wears bright blue knee sleeves.

Act as the scorer. The question is only whether the ball was still LIVE when it left the shooter's hands. It was dead if an official had already stopped play, for example for a foul anywhere on the court or a violation, or if time had already run out. The film has no sound. Look at what the officials do with their arms, whether they were already signalling at the release, and whether players contest, box out and play on after the shot or stop, stand up, walk, turn away or change ends for an inbound. A made shot followed by a normal inbound is live. A missed shot rebounded and played on is live. Do not call a ball dead only because players look relaxed.

There is no fixed share of either answer; do not try to balance them. For every play give:
- dead: probability 0 to 100 that the ball was already dead when it left the shooter's hands.
- after: what happens next: "rebound", "inbound", "freethrow", "stoppage", "end" or "unseen".
- why: one short sentence of visible evidence.

Judge each play before moving on and do not revise earlier ones to fit later ones. Write one JSON object to each answers file you were given, with the play numbers as keys (no leading zeros), each {"dead":..,"after":..,"why":..}. In your final reply say only: how many plays you judged, which ones scored between 20 and 80 on "dead", and whether you opened anything besides these sheets and instructions.
