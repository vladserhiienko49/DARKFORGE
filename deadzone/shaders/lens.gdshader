shader_type spatial;
render_mode blend_mix, cull_back, depth_draw_never;
// Лінзи прицілів.
uniform float view_fov = 0.0;
void vertex() {
	
	if (view_fov > 0.0) {
		float f = 1.0 / tan(radians(view_fov) * 0.5); float a = PROJECTION_MATRIX[1][1] / PROJECTION_MATRIX[0][0];
		PROJECTION_MATRIX[1][1] = sign(PROJECTION_MATRIX[1][1]) * f; PROJECTION_MATRIX[0][0] = f / abs(a);
		Z_CLIP_SCALE = 0.25;
	}
}
void fragment() {
	float f = pow(1.0 - abs(dot(NORMAL, VIEW)), 2.0);
	ALBEDO = vec3(0.03, 0.05, 0.07); ROUGHNESS = 0.08; METALLIC = 0.2; ALPHA = view_fov > 0.0 ? 0.10 + 0.4 * f : 0.75;
}

