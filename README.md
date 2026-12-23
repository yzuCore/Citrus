<p align="center">
  <img src="media/citrus-banner.png" alt="Citrus: tiny Lua scripts for your own Actualic" width="100%">
</p>

<p align="center">
  <a href="https://github.com/yzuCore/Citrus/actions/workflows/tests.yml"><img src="https://github.com/yzuCore/Citrus/actions/workflows/tests.yml/badge.svg" alt="Tests"></a>
  <img src="https://img.shields.io/badge/Lua-5.4-ff8c1a" alt="Lua 5.4">
  <img src="https://img.shields.io/badge/price-free-57f287" alt="Free">
</p>

**Citrus** adds your own commands to a self-hosted [Actualic](https://github.com/yzuCore/Actualic) bot. Write a few lines of Lua, drop the file in a folder, and it becomes a command with Actualic's polished embeds, its own saved data and none of the risk of running a second bot.

~~~lua
command {
  name = "toss",
  description = "Toss a coin",
  run = function(ctx)
    local side = math.random(2) == 1 and "Heads" or "Tails"
    ctx:reply_embed { title = "🪙 " .. side, colour = "info" }
  end,
}
~~~

## Why Citrus

- 🍊 **One file, one command.** No bot code to learn and no restarts: new and changed scripts load by themselves within a few seconds.
- 🔒 **Sealed sandbox.** Scripts can't open files, use the internet, reach your token or touch Python. Endless loops and memory hogs are stopped, and `pcall` can't dodge the limit.
- 💾 **Storage built in.** A store per server and one per person, saved in Actualic's own database. It's covered by its backups and deleted by `?forgetprofile`.
- 🎨 **Looks like Actualic.** Replies use the same embed colours as every other command, and never ping anyone.
- 🧪 **Try it without Discord.** `python -m citrus run` runs a script in your terminal.

<p align="center">
  <img src="media/citrus-terminal.png" alt="Checking and running Citrus scripts in a terminal" width="88%">
</p>

## Get started

Citrus ships with Actualic, so there's nothing extra to download into your bot.

1. In your Actualic folder, install Lua for Python: `python -m pip install -r config/requirements-citrus.txt`.
2. Make a folder for scripts and set `ACTUALIC_CITRUS_SCRIPTS=citrus-scripts` in your `.env`.
3. Copy an example from [`citrus/examples`](citrus/examples) into it and restart the bot.
4. Run `?citrus` to see your commands, and `?citrus toss` to run one.

To write and test scripts on their own, use this repository:

~~~sh
git clone https://github.com/yzuCore/Citrus.git
cd Citrus
python -m pip install -r requirements.txt
python -m citrus run citrus/examples/oracle.lua oracle will it rain?
~~~

**[Read the scripting guide →](citrus/GUIDE.md)** It covers every field of `ctx`, replies, storage and the limits.

### The executor

Citrus has its own app for writing scripts: an editor, a script hub, a console that draws replies the way
Discord shows them, and an orange that watches every run.

~~~sh
python -m pip install -r requirements-app.txt
python -m citrus                       # or: python -m citrus open my-script.lua
~~~

On Windows you can double-click `Citrus.bat` instead. It offers to install what the app needs.

| Key | Does |
| --- | --- |
| F6 | Attach: load the script again and list its commands (opening a script does this for you) |
| F5 | Execute the chosen command, attaching first if the script changed |
| Ctrl+S | Save. A changed example is saved as your own copy in `scripts/` |
| Ctrl+N / Ctrl+O | A fresh script, or open a `.lua` file |
| F8 | Take a script off your bot, if you've linked one. Your copy stays |
| Ctrl+L | Clear the console |

Every run uses the same sandbox as the bot, as "You" in a pretend server, so nothing reaches Discord
unless you link a bot. The stores are kept while the app is open, and the button under them empties them. `--still` keeps the orange still.

### Straight to your bot

Link the executor to your own Actualic with a small `bot.json`, and a script you've saved goes on the bot when you
execute it, as long as it runs without a problem. [The guide shows how](citrus/GUIDE.md#from-the-executor-straight-to-your-bot).
It needs Actualic 2026.12.22.7 or newer.

## Examples

| Script | What it shows |
| --- | --- |
| [`toss.lua`](citrus/examples/toss.lua) | The smallest script: one command, one embed. |
| [`owner.lua`](citrus/examples/owner.lua) | Who owns the server. It needs Actualic 2026.12.23.1 or newer. |
| [`oracle.lua`](citrus/examples/oracle.lua) | Using what people type, with fields and colours. |
| [`tally.lua`](citrus/examples/tally.lua) | A server-wide counter, and a command that needs Manage Server. |
| [`streak.lua`](citrus/examples/streak.lua) | A daily streak for each person, in their own storage. |

## How it's built

Every run gets a fresh Lua 5.4 state, through [lupa](https://github.com/scoder/lupa), with a 32 MB memory cap and an instruction budget. The script sees a hand-picked set of safe functions. Its replies and saved values come back as plain data, which Actualic checks before sending anything to Discord or writing to its database. If a run fails, nothing it changed is saved.

Citrus is developed inside the main Actualic repository. `tools/update_from_actualic.py` copies the engine, guide, examples and tests here. Check a change with `python -m unittest tests.test_citrus.SandboxTests`.

Actualic's other projects are [Control Centre](https://github.com/yzuCore/Actualic-Control-Centre), [Studio](https://github.com/yzuCore/Actualic-Studio) and [Resilience](https://github.com/yzuCore/Actualic-Resilience).

The [Actualic licence](LICENSE.md) applies.
