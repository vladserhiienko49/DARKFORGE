shader_type spatial;
render_mode specular_disabled;
// COLOR: r — ліс, g — скеля, b — дорога/гравій, a — затінення
uniform sampler2D g_a : source_color, filter_linear_mipmap_anisotropic, repeat_enable;
uniform sampler2D g_n : hint_normal, filter_linear_mipmap_anisotropic, repeat_enable;
uniform sampler2D f_a : source_color, filter_linear_mipmap_anisotropic, repeat_enable;
uniform sampler2D f_n : hint_normal, filter_linear_mipmap_anisotropic, repeat_enable;
uniform sampler2D r_a : source_color, filter_linear_mipmap_anisotropic, repeat_enable;
uniform sampler2D r_n : hint_normal, filter_linear_mipmap_anisotropic, repeat_enable;
uniform sampler2D d_a : source_color, filter_linear_mipmap_anisotropic, repeat_enable;
uniform vec4 tint : source_color = vec4(1.0);
uniform float uv = 0.26;
varying vec3 wp;
varying vec3 wn;
void vertex() { wp = VERTEX; wn = NORMAL; }
void fragment() {
	vec2 u = wp.xz * uv; vec3 g = texture(g_a, u).rgb; vec3 f = texture(f_a, u * 0.9).rgb; vec3 d = texture(d_a, u * 0.8).rgb;
	float big = texture(g_a, wp.xz * 0.013).g / 0.29; float n = texture(f_a, wp.xz * 0.05).g;
	// скеля проєктується збоку, щоб текстура не тягнулась по схилах
	vec2 ru = abs(wn.x) > abs(wn.z) ? wp.zy : wp.xy; vec3 r = mix(texture(r_a, wp.xz * 0.11).rgb, texture(r_a, ru * 0.11).rgb, smoothstep(0.25, 0.55, 1.0 - wn.y));
	float kf = smoothstep(0.25, 0.75, COLOR.r + (n - 0.22) * 0.9); float kr = smoothstep(0.3, 0.7, COLOR.g + (n - 0.22) * 0.8); float kd = smoothstep(0.3, 0.7, COLOR.b + (n - 0.22) * 0.8);
	vec3 c = mix(mix(mix(g, f, kf), d, kd), r, kr); ALBEDO = c * tint.rgb * clamp(mix(0.75, 1.15, big * 0.5), 0.6, 1.25) * COLOR.a; ROUGHNESS = 0.95;
	vec3 nn = mix(mix(texture(g_n, u).rgb, texture(f_n, u * 0.9).rgb, kf), texture(r_n, mix(wp.xz, ru, smoothstep(0.25, 0.55, 1.0 - wn.y)) * 0.11).rgb, kr); NORMAL_MAP = nn; NORMAL_MAP_DEPTH = 1.0;
}
