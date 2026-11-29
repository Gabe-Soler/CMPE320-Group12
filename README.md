# CMPE320-Group12
CMPE/CISC 320 - Group Project

**C++ - Fundamentals of Software Dev**

**Board I'm Bored** is a web app that suggests things to do on campus in the free time you have. The back-end is a C++ server (Crow) and the front-end is a React page (Vite + Tailwind). See [Project-Outline.md](Project-Outline.md) for the idea and the team.

## Run it on your computer

### What you need

- A C++17 compiler (`c++`, `g++` or `clang++`) and `make`
- [Node.js](https://nodejs.org) 20.19 or newer (22.12 or newer also works), which includes `npm`
- `curl` and `tar`, plus an internet connection for the first build

On macOS, `xcode-select --install` gives you the compiler, `make`, `curl` and `tar`. On Windows, run these commands inside [WSL](https://learn.microsoft.com/windows/wsl/install), or use the Docker option below.

### Start the app

From the repository root:

```bash
cd Back-End
make web    # install the front-end packages and build the page
make run    # compile the C++ server and start it
```

Then open **http://localhost:8080** in your browser. Press `Ctrl+C` in the terminal to stop the server.

The first `make run` downloads Crow and Asio into `Back-End/third_party/`, so it takes a little longer than later runs.

To check that the server is up without a browser:

```bash
curl http://localhost:8080/api/health
```

If port 8080 is already taken, pick another one:

```bash
make run PORT=9000
```

### Work on the front-end with live reload

Use two terminals. The first runs the C++ server:

```bash
cd Back-End
make run
```

The second runs the Vite dev server:

```bash
cd Front-End
npm install
npm run dev
```

Open **http://localhost:5173**. Changes to files in `Front-End/src` show up in the browser as you save them. The dev server forwards every `/api` request to the C++ server on port 8080.

If the back-end is on another port, tell the dev server where to find it:

```bash
API_PROXY=http://127.0.0.1:9000 npm run dev
```

After you change C++ code, stop the server with `Ctrl+C` and run `make run` again.

### Run it with Docker instead

If you have Docker, you need nothing else installed. From the repository root:

```bash
docker build -t board-im-bored .
docker run --rm -p 8080:8080 board-im-bored
```

Then open **http://localhost:8080**.

### Run the tests

The back-end tests:

```bash
cd Back-End
make test
```

The front-end tests:

```bash
cd Front-End
npm install
npm test
```

### Other commands

Run these from `Back-End/`:

| Command | What it does |
| --- | --- |
| `make build` | Compile the server without starting it |
| `make all` | Build the front-end and the server |
| `make clean` | Delete the compiled files in `build/` |
| `make distclean` | Also delete the downloaded libraries in `third_party/` |

The other front-end commands (`npm run build`, `npm run lint`, `npm run preview`) are listed in [Front-End/README.md](Front-End/README.md).

### If something goes wrong

- **The page says "Front-end build not found".** Run `make web` in `Back-End/`, then start the server again.
- **`make` says "No rule to make target".** Run the `make` commands from inside `Back-End/`, not the repository root.
- **The server will not start because the port is in use.** Start it on another port with `make run PORT=9000`.
