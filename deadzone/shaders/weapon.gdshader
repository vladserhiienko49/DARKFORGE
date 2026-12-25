shader_type spatial;
// Зброя: PBR + потертості на гранях (маска у vertex color) + власний FOV і z-clip для вигляду від першої особи.
uniform sampler2D tex : source_color, filter_linear_mipmap_anisotropic;
uniform sampler2D nrm : hint_normal, filter_linear_mipmap;
uniform sampler2D orm : filter_linear_mipmap;
uniform vec4 tint : source_color = vec4(1.0);
uniform float metal = 0.0;
uniform float rough = 1.0;
uniform float wear = 0.5;
uniform float uv_scale = 1.0;
uniform float view_fov = 0.0;
varying float edge;
void vertex() {
	UV *= uv_scale; edge = COLOR.r;
	if (view_fov > 0.0) {
		float f = 1.0 / tan(radians(view_fov) * 0.5); float a = PROJECTION_MATRIX[1][1] / PROJECTION_MATRIX[0][0];
		PROJECTION_MATRIX[1][1] = sign(PROJECTION_MATRIX[1][1]) * f; PROJECTION_MATRIX[0][0] = f / abs(a);
		Z_CLIP_SCALE = 0.25;
	}
}
void fragment() {
	vec3 o = texture(orm, UV).rgb; vec3 c = texture(tex, UV).rgb * tint.rgb; float n = texture(orm, UV * 0.37).g;
	float w = smoothstep(0.25, 0.95, edge * (0.55 + n)) * wear;
	ALBEDO = mix(c, vec3(0.52, 0.51, 0.49), w * 0.55); METALLIC = clamp(metal * o.b + w * 0.6, 0.0, 1.0);
	ROUGHNESS = mix(clamp(o.g * rough, 0.08, 1.0), 0.32, w); AO = o.r; NORMAL_MAP = texture(nrm, UV).rgb; NORMAL_MAP_DEPTH = 0.7;
}
