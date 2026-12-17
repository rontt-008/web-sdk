// The background's northern lights: the user's northern_lights_idle.blend ('blender stuff' IDLE/, its scripts and
// layers in folders/northern_lights_idle; the user, 2026-12-08: "make this the background"), redone as a WebGL
// shader so the game draws it live instead of playing its 360 rendered frames. It works as the .blend's material
// does (build_scene.py), with the same settings (rig.py), on the same layers (cut by art-source/background.py):
// - the aurora layer (the light the painted aurora adds to the sky; - where it darkens it) is moved about: its
//   columns sway sideways, their tops and their feet each their own way, and its lower edges ripple up and down;
// - its light waxes and wanes in patches along the ribbons, and rays run along them and shimmer, pointing at a
//   spot far above the picture, weaker in the glow low down;
// - stars twinkle on the darker sky;
// - all of it only in the open sky (the sky mask): the mountains, rocks and snow stay as the picture.
// The motion is baked (one row per frame), as in the .blend, so a frame here is the render's frame (checked
// against them: within 4/255, 0.25/255 on average, the picture outside the sky exactly). Loops every
// FRAMES / FPS s. Drawn over the still picture by NorthernLights.svelte, only over the sky (AREA).
//
// No imports, so Node can load it to check it outside the game.

// the picture, and the box of it the shader draws (all of the sky, from the top), in its px; the rows of the
// aurora layer kept (art-source/background.py prints these)
export const PICTURE = { width: 1674, height: 940 };
export const AREA = { x: 0, y: 0, width: 1674, height: 360 };
const LIGHT_ROWS = 380;

// rig.py: FPS 30, LOOP 360
export const FPS = 30;
export const FRAMES = 360;

// the baked motion's strip: its first column's x (px) and its columns; one column of aurora-motion.webp per SPARSE
// of them (the rays' have them all)
const STRIP_X = -240;
const STRIP_WIDTH = 2160;
const SPARSE = 4;
// how the layers are stored (art-source/background.py): the aurora's light up to LIGHT_MAX, the motion's ranges
// (px down, the tops right, the feet right), the rays' and the waxing and waning's (either side of 1)
const LIGHT_MAX = 1;
const DOWN = 16;
const TOP = 28;
const LOW = 20;
const RAYS = 0.6;
const PATCHES = 0.35;

// rig.py: rows where the tops' sway ends and the feet's begins; rays weaker (RAY_LOW x) low down (rows RAY_FADE),
// pointing at RAY_ZENITH and read where they cross row RAY_FOOT; the stars' colour, strength, twinkle (how much,
// how many times a loop) and the sky they show on (linear brightness: fully at the first, gone from the second)
const SWAY_ROWS = [40, 260];
const RAY_LOW = 0.35;
const RAY_FADE = [190, 285];
const RAY_ZENITH = [837, -2600];
const RAY_FOOT = 220;
const STAR_COLOUR = [0.92, 0.96, 1.0];
const STAR_STRENGTH = 1.0;
const STAR_SKY = [0.09, 0.22];
const STAR_TWINKLE = 0.6;
const STAR_TURNS = 3;

// a GLSL float literal
const f = (x: number) => (Number.isInteger(x) ? x.toFixed(1) : String(x));
// rig.py's colours are as they look on screen; the light is added in linear, as in Blender
const linear = (c: number) => (c <= 0.04045 ? c / 12.92 : ((c + 0.055) / 1.055) ** 2.4);

export const VERTEX = `#version 300 es
	in vec2 aPosition;
	in vec2 aUV;
	out vec2 vUV;
	uniform mat3 uProjectionMatrix;
	uniform mat3 uWorldTransformMatrix;
	uniform mat3 uTransformMatrix;
	void main() {
		mat3 mvp = uProjectionMatrix * uWorldTransformMatrix * uTransformMatrix;
		gl_Position = vec4((mvp * vec3(aPosition, 1.0)).xy, 0.0, 1.0);
		vUV = aUV;
	}
`;

// uPicture: the whole picture; uSky (AREA): red the open sky, green a star's brightness, blue when it twinkles;
// uLight: the aurora layer's top LIGHT_ROWS rows; uMotion: a row per frame, its top half the moves (down, tops
// right, feet right), its bottom half the waxing and waning; uRays: a row per frame, the rays; uFrame: the frame
// (0 .. FRAMES - 1). One fragment per px of AREA, drawn at its own size: each px reads the pictures at its middle,
// as the render does. GLSL ES 3.00 (WebGL 2) for texelFetch: the #version line tells Pixi so.
export const FRAGMENT = `#version 300 es
	precision highp float;
	precision highp int;
	in vec2 vUV;
	out vec4 finalColor;
	uniform sampler2D uPicture;
	uniform sampler2D uSky;
	uniform sampler2D uLight;
	uniform sampler2D uMotion;
	uniform sampler2D uRays;
	uniform float uFrame;
	uniform vec4 uColor;

	const float TAU = 6.283185307179586;

	vec3 toLinear(vec3 c) {
		return mix(c / 12.92, pow((c + 0.055) / 1.055, vec3(2.4)), step(vec3(0.04045), c));
	}
	vec3 toScreen(vec3 c) {
		return mix(c * 12.92, 1.055 * pow(c, vec3(1.0 / 2.4)) - 0.055, step(vec3(0.0031308), c));
	}
	// Blender's Map Range (smoothstep, clamped): c at v = a to d at v = b
	float ramp(float v, float a, float b, float c, float d) {
		float t = clamp((v - a) / (b - a), 0.0, 1.0);
		return c + t * t * (3.0 - 2.0 * t) * (d - c);
	}

	// the aurora layer at a px (held at its edges, as Blender's Extend), read linearly between px as the render
	// does: by hand, since it is stored as sqrt (finer near 0) and the reading has to be of the light itself
	vec3 light(ivec2 p) {
		vec3 s = texelFetch(uLight, clamp(p, ivec2(0), ivec2(${PICTURE.width - 1}, ${LIGHT_ROWS - 1})), 0).rgb * 2.0 - 1.0;
		return sign(s) * s * s * ${f(LIGHT_MAX)};
	}
	vec3 aurora(vec2 a) {
		vec2 g = a - 0.5;
		vec2 i = floor(g);
		vec2 t = g - i;
		ivec2 p = ivec2(i);
		return mix(mix(light(p), light(p + ivec2(1, 0)), t.x), mix(light(p + ivec2(0, 1)), light(p + ivec2(1, 1)), t.x),
			t.y);
	}

	void main() {
		ivec2 ip = ivec2(floor(vUV * vec2(${f(AREA.width)}, ${f(AREA.height)})));
		vec2 px = vec2(ip) + 0.5 + vec2(${f(AREA.x)}, ${f(AREA.y)});
		vec4 stored = texelFetch(uPicture, ip + ivec2(${AREA.x}, ${AREA.y}), 0);
		vec3 sky = texelFetch(uSky, ip, 0).rgb;
		// not sky: the picture as it is
		if (sky.r <= 0.0) {
			finalColor = vec4(stored.rgb, 1.0) * uColor;
			return;
		}
		vec3 picture = toLinear(stored.rgb);

		// the motion here: moved down (ripple), right (the tops' and the feet's sway, mixed by height), light x patches
		float column = (px.x - ${f(STRIP_X)} - ${f((SPARSE - 1) / 2)}) / ${f(SPARSE)};
		vec2 at = vec2((column + 0.5) / ${f(STRIP_WIDTH / SPARSE)}, (uFrame + 0.5) / ${f(2 * FRAMES)});
		vec3 moves = texture(uMotion, at).rgb * 2.0 - 1.0;
		float patches = 1.0 + (texture(uMotion, at + vec2(0.0, 0.5)).r * 2.0 - 1.0) * ${f(PATCHES)};
		float down = moves.r * ${f(DOWN)};
		float right = mix(moves.g * ${f(TOP)}, moves.b * ${f(LOW)}, ramp(px.y, ${f(SWAY_ROWS[0])}, ${f(SWAY_ROWS[1])}, 0.0, 1.0));
		// where the aurora seen here comes from
		vec2 a = vec2(px.x - right, px.y - down);
		vec3 au = aurora(a);

		// rays: along lines to RAY_ZENITH, read where they cross row RAY_FOOT; weaker low down, in the glow
		float foot = ${f(RAY_ZENITH[0])} + (a.x - ${f(RAY_ZENITH[0])}) * (${f(RAY_FOOT - RAY_ZENITH[1])} / (a.y - ${f(RAY_ZENITH[1])}));
		vec2 ray = vec2((foot - ${f(STRIP_X)} + 0.5) / ${f(STRIP_WIDTH)}, (uFrame + 0.5) / ${f(FRAMES)});
		float rays = (texture(uRays, ray).r * 2.0 - 1.0) * ${f(RAYS)} * ramp(px.y, ${f(RAY_FADE[0])}, ${f(RAY_FADE[1])}, 1.0, ${f(RAY_LOW)}) + 1.0;

		// its light (the parts that brighten the sky) waxing, waning and shimmering; the parts that darken it as they are
		vec3 moved = max(au, 0.0) * (patches * rays) + min(au, 0.0);

		// the stars, twinkling STAR_TURNS times a loop, only seen on the darker sky
		float turn = uFrame * ${f((2 * Math.PI) / FRAMES)};
		float twinkle = sin(sky.b * TAU + turn * ${f(STAR_TURNS)}) * ${f(-0.5 * STAR_TWINKLE)} + ${f(1 - 0.5 * STAR_TWINKLE)};
		float seen = ramp(dot(picture + moved, vec3(0.2126, 0.7152, 0.0722)), ${f(STAR_SKY[0])}, ${f(STAR_SKY[1])}, 1.0, 0.0);
		vec3 stars = vec3(${STAR_COLOUR.map((c) => f(linear(c))).join(', ')}) * (sky.g * twinkle * seen * ${f(STAR_STRENGTH)});

		// the picture + (aurora + stars) x sky
		vec3 colour = max(picture + (moved + stars) * sky.r, 0.0);
		finalColor = vec4(toScreen(clamp(colour, 0.0, 1.0)), 1.0) * uColor;
	}
`;
