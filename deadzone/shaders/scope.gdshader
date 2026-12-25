shader_type canvas_item;
uniform float aspect = 1.78;
uniform vec2 sway = vec2(0.0);
void fragment() {
	vec2 p = (UV - 0.5) * vec2(aspect, 1.0) - sway;
	float r = length(p);
	float edge = smoothstep(0.425, 0.44, r);
	float line = (1.0 - smoothstep(0.0008, 0.0018, min(abs(p.x), abs(p.y)))) * step(0.012, r);
	float thick = (1.0 - smoothstep(0.004, 0.0055, min(abs(p.x), abs(p.y)))) * step(0.22, r);
	vec2 q = abs(p); float t = 0.0;
	for (int i = 1; i < 6; i++) { float d = float(i) * 0.035; t = max(t, (1.0 - smoothstep(0.0025, 0.0035, length(vec2(p.x, p.y - d))))); t = max(t, (1.0 - smoothstep(0.0025, 0.0035, length(vec2(q.x - d, p.y))))); }
	float dotc = 1.0 - smoothstep(0.0016, 0.0028, r);
	float vg = smoothstep(0.30, 0.43, r) * 0.75;
	COLOR = vec4(vec3(0.75, 0.08, 0.04) * dotc, max(max(edge, vg), max(max(line, thick), max(t, dotc)) * 0.92));
}
