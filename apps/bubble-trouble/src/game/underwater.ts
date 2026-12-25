// The sea floor behind the start screen and the base game: the user's underwater_idle.blend ('blender stuff' IDLE/, its
// scripts and layers in folders/underwater_idle; the user, 2026-12-24: "add this background"), drawn live (liveScene.ts,
// art-source/background.py). Its shader: the water's surface and the light on the sand shifted and lit by sets of ripples, the
// sun's rays swinging, each brightening and dimming in its own time, and the far corals giving a little in the current.
import { float, gust, ripples, sines, vec, type Scene } from './liveScene';
import { RIG } from './underwaterRig';

const { picture, current, surface, sand, rays, flex } = RIG;

const fragment = `#version 300 es
precision highp float;
in vec2 vAt; // px in the picture
in float vRay; // which ray this place lies on: its x at the surface
out vec4 finalColor;
uniform sampler2D uPicture; // the painting without its moving parts
uniform sampler2D uMaps; // where the rays may change the picture, how far the far corals give, the light on the sand
uniform sampler2D uRays; // what the rays add to the water: (byte - zero) x step
uniform float uTurn; // 0 .. 1 round the loop

const vec2 SIZE = ${vec([picture.width, picture.height])};
const float TAU = 6.283185307;
// the three strips the scene is built of: the surface, the water, the sand
const float WATER = 210.0;
const float SAND = 830.0;

${gust(current.waves)}
${ripples('SURFACE', surface.far, surface.slant, surface.ripples)}
${ripples('SAND', sand.near - sand.far, sand.slant, sand.ripples)}

// (mirrored at its edges)
vec3 painting(vec2 at) {
	vec2 uv = at / SIZE;
	return textureLod(uPicture, 1.0 - abs(1.0 - abs(uv)), 0.0).rgb;
}
vec3 ray(float x, float y) {
	vec3 adds = textureLod(uRays, vec2(x / SIZE.x, min(y / ${float(rays.height)}, 1.0)), 0.0).rgb;
	return (adds * 255.0 - ${vec(rays.zero)}) * ${vec(rays.step)};
}

void main() {
	vec2 p = vAt;
	vec2 at = p;
	vec3 maps = textureLod(uMaps, p / SIZE, 0.0).rgb;
	// the far corals give a little in the current
	if (p.y >= WATER) at.x -= maps.g * ${float(flex)} * gust(p.x / SIZE.x * ${float(current.lag)});

	vec3 colour;
	if (p.y < WATER) {
		// the net of light on the surface: it shifts with the ripples, and its lines glow as they pass
		float size = max(${float(surface.far)} - p.y, 1.0) / ${float(surface.far)};
		float fade = 1.0 - smoothstep(${surface.fade.map(float).join(', ')}, p.y);
		vec3 pull = SURFACE_ripples(p.x, size);
		at += pull.xy * pow(size, ${float(surface.farPower)}) * fade;
		float light = pull.z * fade;
		colour = painting(at);
		float bright = smoothstep(0.22, 0.65, colour.r);
		colour *= 1.0 + light * ${float(surface.shade)};
		colour += ${vec(surface.net)} * light * bright * ${float(surface.glow)};
	} else if (p.y >= SAND) {
		float size = max(p.y - ${float(sand.far)}, 1.0) / ${float(sand.near - sand.far)};
		vec3 pull = SAND_ripples(p.x, size);
		at += pull.xy * pow(size, ${float(sand.farPower)}) * maps.b;
		float light = pull.z * maps.b;
		colour = painting(at);
		float bright = smoothstep(0.05, 0.40, colour.r - colour.b);
		colour *= 1.0 + light * (bright * ${float(sand.glow)} + ${float(sand.shade)});
	} else {
		colour = painting(at);
	}

	if (p.y < SAND) {
		// the rays swing from the surface down, each brightening and dimming as slow waves of light pass across them
		float begin = smoothstep(${rays.start.map(float).join(', ')}, p.y) * maps.r;
		float off = gust(vRay * ${float(rays.lag / picture.width)} + 0.03) * ${float(rays.swing)} * max(p.y - ${float(rays.origin)}, 0.0);
		float much = 1.0
		+ ${sines(rays.light.map(([gap, times, share, phase]) => `sin((vRay / ${float(gap)} + uTurn * ${float(times)}) * TAU + ${float(phase)}) * ${float(share)}`))};
		vec3 adds = ray(at.x - off, at.y) * much - ray(at.x, at.y);
		// and a few faint ones more glide between them, where three slow waves of light meet
		float from = vRay - off * 0.6;
		float beam = ${sines(rays.beams.map(([gap, times, phase]) => `sin((from / ${float(gap)} + uTurn * ${float(times)}) * TAU + ${float(phase)})`))};
		beam = smoothstep(0.55, 2.6, beam) * (1.0 - smoothstep(330.0, 640.0, p.y)) * ${float(rays.beamLight)};
		colour += (adds + ${vec(rays.beamColour)} * beam) * begin;
	}
	finalColor = vec4(clamp(colour, 0.0, 1.0), 1.0);
}`;

export const UNDERWATER = {
	rig: RIG,
	fragment,
	painting: 'background',
	pieces: 'underwaterPieces',
	maps: { uMaps: 'underwaterMaps', uRays: 'underwaterRays' },
} as const satisfies Scene;
