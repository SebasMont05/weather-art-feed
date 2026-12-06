# Weather Art Feed for Projectivy

Every 30 minutes GitHub checks your local weather and publishes a set of
public-domain paintings (Art Institute of Chicago) that match it — rain scenes
when it rains, snowy Monets when it snows, moonlit nocturnes at night, sunsets
at golden hour. Projectivy's **Overflight** plugin shows them as your TV wallpaper.

| Weather | Art it looks for |
|---|---|
| Clear day | sunlit landscapes, gardens, blue skies |
| Within 1 h of sunrise/sunset | sunsets, sunrises, dusk |
| Clear night | moonlight, nocturnes, stars |
| Partly cloudy | cloudscapes, river landscapes |
| Overcast | grey days, harbors |
| Fog | fog, mist, haze |
| Rain / drizzle | rain, wet streets, umbrellas |
| Snow | snow, winter, ice |
| Thunderstorm | storms, stormy seas, shipwrecks |

## Setup (one time, all in a web browser)

1. **Create a public repository** on GitHub named `weather-art-feed`.
2. **Upload the files**: on the repo page, *Add file → Upload files*, drag in
   `weather_art.py`, `README.md` and the `.github` folder, then *Commit changes*.
   (If the `.github` folder won't drag in, use *Add file → Create new file*, name it
   `.github/workflows/update.yml` and paste that file's contents.)
3. **Add your location as secrets**: *Settings → Secrets and variables → Actions →
   New repository secret*:
   - `WEATHER_LAT` — e.g. `40.7128`
   - `WEATHER_LON` — e.g. `-74.0060`
   (Google Maps: right-click your home → the first line is lat, lon.)
   Optional: under the *Variables* tab, add `TEMP_UNIT` = `celsius`.
4. **Run it once**: *Actions* tab → enable workflows if asked → *Update weather art* →
   *Run workflow*. After ~30 s a `wallpapers.json` file appears in the repo.
5. **Your feed link** is:
   `https://raw.githubusercontent.com/<your-username>/weather-art-feed/main/wallpapers.json`
6. On the TV: Projectivy **Settings → Appearance → Wallpaper → Overflight**, and set
   its source to the link above.

## Notes
- Your coordinates stay in secrets; the public feed only shows the weather and temperature.
- GitHub pauses scheduled jobs in repos with no activity for 60 days; the feed's own
  commits normally count as activity, but if it ever stops, press *Run workflow* again.
- Picks only change when the weather changes or every 3 hours, so the repo isn't flooded
  with commits.
