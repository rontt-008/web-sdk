// The inside of the sunken ship, behind every bonus: the user's sunken_ship_idle.blend ('blender stuff' IDLE/, its scripts and
// layers in folders/sunken_ship_idle; the user, 2026-12-25: "this background is for the bonuses it should be as the
// background in every bonus"), drawn live (liveScene.ts, art-source/background.py). Its shader: the sea behind the holes in the
// deck and behind the portholes shifted and lit by sets of ripples, the sun's rays swinging, each brightening and dimming in
// its own time, a few faint ones gliding between them, the net of light on the floor drifting and glowing, and the far corals
// giving a little in the current.
import { float, gust, ripples, sines, vec, waves, type Scene } from './liveScene';
import { RIG } from './shipRig';

const { picture, current, surface, portholes, floor, rays, flex, waterHeight, netFrom } = RIG;

const fragment = `#version 300 es
precision highp float;
in vec2 vAt; // px in the picture
in float vRay; // which ray this place lies on: its x up at the hole
out vec4 finalColor;
uniform sampler2D uPicture; // the painting without its moving parts
uniform sampler2D uMaps; // where the rays may change the picture, how far the far corals give, where the floor's net may move
uniform sampler2D uRays; // what the rays add to the water: (byte - zero) x step
uniform sampler2D uWater; // the sea behind the ship, running on past the edges of its holes
uniform sampler2D uHoles; // where it is seen
uniform sampler2D uNet; // what the net of light adds to the floor
uniform float uTurn; // 0 .. 1 round the loop

const vec2 SIZE = ${vec([picture.width, picture.height])};
const float TAU = 6.283185307;
// the three strips the scene is built of: under the deck's holes, the hull with its portholes, the floor
const float HULL = 240.0;
const float FLOOR = 600.0;
${gust(current.waves)}
${ripples('SURFACE', surface.far, surface.slant, surface.ripples)}
${waves('PORT', portholes.ripples)}
${ripples('FLOOR', floor.near - floor.far, floor.slant, floor.ripples)}

vec3 painting(vec2 at) {
	return textureLod(uPicture, at / SIZE, 0.0).rgb;
}
vec3 water(vec2 at) {
	return textureLod(uWater, at / vec2(SIZE.x, ${float(waterHeight)}), 0.0).rgb;
}
vec3 net(vec2 at) {
	return textureLod(uNet, vec2(at.x / SIZE.x, (at.y - ${float(netFrom)}) / (SIZE.y - ${float(netFrom)})), 0.0).rgb;
}
vec3 ray(float x, float y) {
	vec3 adds = textureLod(uRays, vec2(x / SIZE.x, min(y / ${float(rays.height)}, 1.0)), 0.0).rgb;
	return (adds * 255.0 - ${vec(rays.zero)}) * ${vec(rays.step)};
}

void main() {
	vec2 p = vAt;
	vec3 maps = textureLod(uMaps, p / SIZE, 0.0).rgb;
	vec3 colour;

	if (p.y >= FLOOR) {
		// the far corals give a little in the current
		colour = painting(vec2(p.x - maps.g * ${float(flex)} * gust(p.x / SIZE.x * ${float(current.lag)}), p.y));
		// the net of light: taken off the planks and laid back where the ripples and the current take it, its lines
		// brightening and dimming
		float size = max(p.y - ${float(floor.far)}, 1.0) / ${float(floor.near - floor.far)};
		vec3 pull = FLOOR_ripples(p.x, size);
		pull.x += gust(0.05) * ${float(floor.drift)};
		vec3 there = net(p + pull.xy * pow(size, ${float(floor.farPower)})) * (pull.z * ${float(floor.glow)} + 1.0);
		colour += (there - net(p)) * maps.b;
	} else {
		colour = painting(p);
		// the sea behind the holes: it shifts with the ripples, and its bright net glows as they pass
		float seen = p.y < ${float(waterHeight)} ? textureLod(uHoles, p / vec2(SIZE.x, ${float(waterHeight)}), 0.0).r : 0.0;
		if (seen > 0.0) {
			vec3 pull;
			if (p.y < HULL) {
				float size = max(${float(surface.far)} - p.y, 1.0) / ${float(surface.far)};
				pull = SURFACE_ripples(p.x, size);
				pull.xy *= pow(size, ${float(surface.farPower)});
			} else {
				pull = PORT_ripples(p);
			}
			vec3 sea = water(p + pull.xy);
			float bright = smoothstep(0.22, 0.65, sea.r);
			sea *= 1.0 + pull.z * ${float(surface.shade)};
			sea += ${vec(surface.net)} * pull.z * bright * ${float(surface.glow)};
			colour = mix(colour, sea, seen);
		}

		// the rays swing from the holes down, each brightening and dimming as slow waves of light pass across them
		float off = gust(vRay * ${float(rays.lag / picture.width)} + 0.03) * ${float(rays.swing)} * max(p.y - ${float(rays.origin)}, 0.0);
		float much = 1.0
		+ ${sines(rays.light.map(([gap, times, share, phase]) => `sin((vRay / ${float(gap)} + uTurn * ${float(times)}) * TAU + ${float(phase)}) * ${float(share)}`))};
		vec3 adds = ray(p.x - off, p.y) * much - ray(p.x, p.y);
		// and a few faint ones more glide between them, where three slow waves of light meet
		float from = vRay - off * 0.6;
		float beam = ${sines(rays.beams.map(([gap, times, phase]) => `sin((from / ${float(gap)} + uTurn * ${float(times)}) * TAU + ${float(phase)})`))};
		beam = smoothstep(0.35, 2.6, beam) * (1.0 - smoothstep(300.0, 600.0, p.y)) * ${float(rays.beamLight)};
		colour += (adds + ${vec(rays.beamColour)} * beam) * maps.r;
	}
	finalColor = vec4(clamp(colour, 0.0, 1.0), 1.0);
}`;

export const SUNKEN_SHIP = {
	rig: RIG,
	fragment,
	painting: 'ship',
	pieces: 'shipPieces',
	maps: {
		uMaps: 'shipMaps',
		uRays: 'shipRays',
		uWater: 'shipWater',
		uHoles: 'shipHoles',
		uNet: 'shipNet',
	},
} as const satisfies Scene;
