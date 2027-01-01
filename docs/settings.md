# Settings

Everything applies at once and is saved by itself. Numbers are percentages of the stick's travel unless
they say otherwise. Click a number to type an exact one. Each stick has its own settings; **Change both
together** keeps them the same.

In the picture, the orange dot is your thumb and the green one is what the game gets. Shaded areas hold a
direction at zero, and the green line is the furthest the game sees.

## Profiles

A profile is one setup for both sticks. To make one for a game, press **New**, start the game, and pick it
under **Game**: running games show up in that list.

**Use it** decides when the profile is used:

| Choice | Meaning |
|---|---|
| With its game | From when the game starts until it closes, within about 2 seconds |
| On | Now, whatever is running, until you change it back. Only one profile can be on |
| Off | Never, even while its game runs |

The first of these that fits is used:

1. The profile that is **On**.
2. The profile of the running game. If two of the games run, the one found first keeps its profile until
   it closes. If two profiles have the same game, the higher one in the list wins.
3. The one chosen under **When no profile's game is running**.
4. None: the sticks pass through untouched, drift included.

Drag profiles to change their order, or use **Move up** and **Move down**.

## Shape

| Setting | What it does |
|---|---|
| Raw | No limit: whatever the stick reports |
| Circle | Full tilt is the same distance in every direction |
| Square | Diagonals reach the corners, full X and full Y at once. The stick is left alone until it touches the rim |
| Square, classic | Stretches every diagonal instead of only the rim |
| Hybrid | Straight along the top and bottom, round at the sides |
| Top and bottom edge length | Hybrid only: how far the straight edges run before turning round |
| Full tilt at | The tilt that counts as 100. Lower it if the stick never gets there |

**Diagonal stability** turns your diagonals. **Angle** is what a 45° push becomes, measured from straight up
or down, so 40° is closer to straight ahead. **Reach** is how far in from the rim it works: 0 is off, 100 is
the whole stick. It turns the stick but doesn't hold it there; for that, add an **X** deadzone, which follows
the same angle.

## Edges

Areas near full tilt that straighten the stick. They are widest at the rim and narrow to nothing at the
center.

| Setting | What it does |
|---|---|
| X width | Left and right stay exactly horizontal |
| Upper Y width | Up stays exactly vertical |
| Lower Y width | Down stays exactly vertical |
| Edge smoothing | 0 is a clean step at the border, 100 fades in from the middle line |

**Timed outer edges** use other widths for a moment after you press a button. The straightened stick reaches
the game together with the button press. A timed width of 0 keeps the normal width.

## Center

| Setting | What it does |
|---|---|
| Center deadzone | A circle or square in the middle where the game gets 0. Make it a little bigger than your drift |
| Cross | Holds the straight directions, with the same width along the whole stick |
| X | Holds the diagonals |
| Fade in | How gently movement starts on the way out. The fade is inside the deadzone, so past it the stick is exact |

## Response

![The response curve](curve.png)

The curve sets how far the game sees for each tilt. Its direction and full tilt stay the same. Click to add a
point (up to 6), drag to move it, right-click to remove it.

**Start at** begins the curve above 0, to skip a deadzone built into a game. Leave it at 0 if the game's own
deadzone is off.

Sensitivity, invert and max output come last.

## Clean up

![A measured stick](clean-up.png)

Measures one stick: five flicks for where it rests, three turns for how far it reaches in 32 directions.
Afterwards it rests at 0 and reaches full tilt all the way round. This belongs to your controller, so every
profile uses it. Sticks that no profile is used for aren't corrected.

Sticks rarely rest in exactly the same place, so it also suggests a center deadzone that covers the
difference.

## Order

clean-up → full tilt → center deadzone → cross or X → outer edges → diagonal angle → response curve →
outer shape → sensitivity, invert and max output
