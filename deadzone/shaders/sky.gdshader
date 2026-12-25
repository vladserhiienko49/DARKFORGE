shader_type sky;
uniform vec3 top : source_color = vec3(0.05);
uniform vec3 horizon : source_color = vec3(0.3);
uniform vec3 ground : source_color = vec3(0.02);
uniform vec3 cloud : source_color = vec3(0.2);
uniform vec3 glow : source_color = vec3(0.8, 0.4, 0.2);
uniform float cover = 0.5;
uniform sampler2D noise : repeat_enable, filter_linear_mipmap;
void sky() {
	vec3 d = EYEDIR; float h = clamp(d.y, 0.0, 1.0); vec3 c = mix(horizon, top, pow(h, 0.45));
	if (d.y > 0.0) {
		vec2 uv = d.xz / (d.y + 0.18) * 0.16; float n = texture(noise, uv + TIME * 0.0006).r * 0.6 + texture(noise, uv * 2.7 - TIME * 0.001).r * 0.4;
		float k = smoothstep(1.0 - cover, 1.25 - cover, n); c = mix(c, cloud * (0.55 + n * 0.7), k * smoothstep(0.0, 0.22, d.y));
	} else { c = mix(horizon, ground, clamp(-d.y * 6.0, 0.0, 1.0)); }
	if (LIGHT0_ENABLED) { float s = max(dot(d, LIGHT0_DIRECTION), 0.0); c += glow * (pow(s, 6.0) * 0.35 + pow(s, 60.0) * 0.6); }
	COLOR = c;
}
