# CLI tool and Pygame Game
## Contents
- <strong>SysTools</strong>
  - <p>CLI to organize files and display sysinfo</p>
- <strong>Swarm(Game)</strong>
  - Simple top-down shooter made in Pygame combined with Pyscript to play in the web
<details>
<summary>SysTools</summary>

### Usage
<p>Run SysTools with <code>python3 main.py &lt;options&gt;</code>

---

#### Organizing files
- <code>python3 main.py --organize</code>
  - This organizes all files in the current folders
- <code>python3 main.py --organize /path/to/directory</code>
  - This organizes all files in the path provided
- <code>python3 main.py --organize &lt;path&gt; --skip-confirmation</code>
  - This organizes all files in the path provided without asking for confirmation; a path is not required

---
#### sysinfo
- <code>python3 main.py --info</code>
  - This will display system information such as <em>Operating system, CPU, Memory, Python Version, and Disk Details</em>

---
#### Dummy file generator
<p>This is implemented to test the file organizer. It will make a folder of dummy files in a directory called dummy in your current directory</p>
</details>
<details>
<summary>Swarm</summary>

### About this game
<p>This is a simple topdown shooter made with Pygame and Pyscript</p>
<p>It includes a builtin bot and global highscore</p>
<em><strong>Notes:</strong> The global highscore tends to glitch out and it is simply using a global key value storage, therefore it is not secure</em>
<p>You can play it here:<a href="https://s125371.xyz.ci/games/topdown"</a></p>
#### Controls
| Keys | Action |
| :--- | :--- |
| WASD | Movement |
| Mouse | Aim |
| Left Click | Shoot |
| TAB | Pause |
| Enter | Start Game |
| M | Enable bot |
| Q | Quits after game over |
#### Instructions
<p>Press ENTER to start the game. You are the <strong>BLUE</strong> circle. Avoid or shoot the <strong>RED, BLUE, GREY, or MAGNETA</strong> circles. The MAGNETA is the only enemy capable of shooting at you.</p>
<p>Pick up health packs(<strong>GREEN</strong> circles) when your hp bar (the bar above you) is low, and pick up ammo(<strong>YELLOW</strong> circles) when your ammo is low. The PURPLE orbs give me 10 seconds of shotgun and the ORANGE orb gives 10 seconds of infinite ammo.</p>
<p>You can have a maximum of 100 bullets and 20 hp at once, and picking up more will waste them. Each hit from the enemy takes 1 hp, and each bullet takes 1 hp from the enemy.</p>
<p>Each health pack gives you 5 more hp, and each ammo gives you 10 bullets. Loots that have not been claimed after 10 seconds will expires and disappear</p>
<p>The enemies spawn from the edge of thes creen and increase in frequency. You can see the frequency of enemy spawning in your HUD on the topleft of your screen. The minimum is 0.4 seconds.</p>
<p>If you move to the edge of the screen, you will warp  to the other side. However, bullets and enemies do not warp.</p>
</details>

## Images
<img src="swarm-start.png">
<img src="swarm-bot.gif">
