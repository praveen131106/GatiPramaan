# Implementation guide

Follow the steps in order. Each ends with a check. Do not move on until it passes.

## Step 1. Set up the laptop (30 min)

1. Install Python 3.10 or newer from python.org. On Windows, tick "Add Python to PATH".
2. Install Git and VS Code.
3. Open a terminal in the project folder:

```bash
python -m venv .venv
# Windows:        .venv\Scripts\activate
# Linux or Mac:   source .venv/bin/activate
pip install -r requirements.txt
python -m pytest -q
```

**Check:** tests pass. Two may be skipped if g++ or Node.js is missing.

## Step 2. Put it on GitHub (15 min)

Create an empty repository named `GatiPramaan` on GitHub, then:

```bash
git init
git add .
git commit -m "GatiPramaan proof of concept"
git branch -M main
git remote add origin https://github.com/YOUR-USERNAME/GatiPramaan.git
git push -u origin main
```

**Check:** open the link in a private browser window.

## Step 3. Get real speeds with a phone (half a day)

This gives you real evidence without any hardware.

**Safety:** go in pairs, in daylight, well off the carriageway. Use a campus or village road and get permission. Never step onto the road to measure or film.

1. Find two fixed marks 20 to 30 m apart, such as poles. Measure the distance along the roadside with a tape.
2. Fix the phone side-on, 10 m or more from the lane. Film at 60 fps if possible for 30 minutes.
3. Open one frame in any image viewer. Note the pixel column of each mark (x1 and x2).
4. Run:

```bash
python -m tools.video_speed road.mp4 --x1 200 --x2 1080 --metres 20 --direction right
```

5. **Validate:** ask a friend to drive past 10 times at a steady speed within the limit, using a GPS speed app. Compare. Report the average error, including the bad runs.
6. Film with a fixed camera only, and one lane at a time. Marks and vehicles must be at nearly the same distance from the camera. If the poles are behind the road, the speed will read wrong, so use marks at the lane edge.
7. Delete the video after use.

**Check:** you have a CSV file, the mean, the 85th percentile and an error figure.

## Step 4. Bench prototype (2 days once parts arrive)

Wiring is in `../hardware/BILL_OF_MATERIALS.md`.

1. Install the PlatformIO extension in VS Code.
2. In `firmware/src/main.cpp` set `LIMIT_KMH`, `SEED`, `TRIAL_START` and `AP_PASS`.
3. Set the DS3231 clock once with the RTClib example "ds3231", using Indian time.
4. Build and upload:

```bash
cd firmware
pio run -e gate -t upload
pio run -e witness -t upload
pio device monitor
```

This firmware has not been compiled for a board yet, so expect small fixes. Fix them before you change any logic.

5. Walk towards the radar at more than 5 km/h, then away. Only the approach should be logged. If it is the other way round, change `APPROACH`.
6. Join the "GatiPramaan" Wi-Fi and open `http://192.168.4.1/log.csv`.

**Check:** 10 passes give about 10 log rows, and the display goes blank when nobody is there.

## Step 5. Campus road test (2 days)

1. Get written permission from the college.
2. Aim the radar along the lane, about 2 m high and as close to the lane as is safe.
3. Compare 50 passes with the phone method or a GPS speed app.
4. Repeat at night. In light rain, test only with a protected unit.

**Check:** average error under 3 km/h, and at least 90% of vehicles counted. If not, report the true numbers and fix the mounting.

## Step 6. Village pilot (17 days, needs permission)

1. Choose a site with 200 or more vehicles a day each way, straight for 100 m, with no speed breaker near it.
2. Get written agreement from the road owner (PWD or NHAI), police and panchayat.
3. Email the seed and start time to CoERS or your guide **before** you start.
4. Run 3 blank days, then 14 trial days. Check both units daily.
5. Analyse on day 7, and on day 14 if undecided:

```bash
python -m gatipramaan analyse witness_log.csv --seed 2027 --limit 50
```

Set `TRIAL_START` to midnight on trial day 1. Before that the display stays blank and the unit saves to `baseline.csv` on its own.

**Check:** publish the verdict even if it is UPGRADE.

## Step 7. Production version

Outdoor display, IP65 box, surge protection, watchdog, battery log, WPC equipment approval check, vibration and heat tests, and a maintenance contract.
