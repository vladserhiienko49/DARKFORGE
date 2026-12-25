shader_type spatial;
render_mode cull_disabled, depth_draw_opaque, specular_disabled;
uniform sampler2D tex : source_color, filter_linear_mipmap;
uniform vec4 tint : source_color = vec4(1.0);
uniform float sway = 0.06;
uniform float cut = 0.32;
void vertex() {
	vec3 w = (MODEL_MATRIX * vec4(VERTEX, 1.0)).xyz; float a = TIME * 1.3 + w.x * 0.35 + w.z * 0.27;
	float k = sway * smoothstep(0.0, 1.0, UV.y < 0.5 ? 1.0 : 1.0 - UV.y); VERTEX += vec3(sin(a), 0.25 * sin(a * 1.7), cos(a * 0.8)) * k;
}
void fragment() {
	vec4 c = texture(tex, UV); ALBEDO = c.rgb * tint.rgb; ROUGHNESS = 1.0; NORMAL = normalize(FRONT_FACING ? NORMAL : NORMAL);
	ALPHA = c.a; ALPHA_SCISSOR_THRESHOLD = cut; BACKLIGHT = c.rgb * tint.rgb * 0.45;
}
