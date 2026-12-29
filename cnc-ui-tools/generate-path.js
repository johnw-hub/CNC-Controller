const fs = require('fs');
const os = require('os');

const library = require('gcode-toolpath');
const Toolpath = library.default || library.Toolpath || library;

async function main() {
    const base = "http://127.0.0.1:8000";

    const authResponse = await fetch(base + "/api/signin", {
        method: "POST",
        headers: {"Content-Type": "application/json"},
        body: "{}"
    });

    if (!authResponse.ok) {
        throw new Error("Authentication failed");
    }

    const auth = await authResponse.json();

    const headers = {
        Authorization: "Bearer " + auth.token
    };

    const response = await fetch(
        base + "/api/controllers", {headers}
    );

    const controllers = await response.json();
    const port = controllers[0].port;

    const params = new URLSearchParams({port});

    const programResponse = await fetch(
        base + "/api/gcode?" + params, {headers}
    );

    const program = await programResponse.json();

    if (typeof program.data !== "string") {
        throw new Error("No valid G-code loaded");
    }

    const segments = [];
    let lines = 0;
    let arcs = 0;

    const toolpath = new Toolpath({
        addLine: (modal, v1, v2) => {
            lines++;

            segments.push({
                motion: modal.motion,
                start: v1,
                end: v2
            });
        },

        addArcCurve: (modal, v1, v2, center) => {
            arcs++;

            segments.push({
                motion: modal.motion,
                plane: modal.plane,
                start: v1,
                end: v2,
                center: center
            });
        }
    });

    console.time("Toolpath generation");

    toolpath.loadFromString(program.data, (err) => {
        if (err) {
            console.error(err);
            process.exitCode = 1;
            return;
        }

        console.timeEnd("Toolpath generation");

        const output = os.homedir() + "/planned-toolpath.json";

        fs.writeFileSync(output, JSON.stringify({
            name: program.name,
            units: "mm",
            segments: segments
        }));

        console.log("Program:", program.name);
        console.log("Linear moves:", lines);
        console.log("Circular moves:", arcs);
        console.log("Total segments:", segments.length);
        console.log("Saved:", output);
    });
}

main().catch(console.error);
