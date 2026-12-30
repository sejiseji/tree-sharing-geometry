shader_type spatial;
render_mode unshaded,cull_disabled;
uniform float phase = 0.0;
uniform float season = 0.0;
void vertex() {
 VERTEX.x += sin(phase + UV.x) * 0.12;
 VERTEX.z += cos(phase + UV.y) * 0.12;
}
void fragment() {
 ALBEDO = mix(COLOR.rgb, COLOR.rgb * vec3(1.32, 0.69, 0.29) + vec3(0.11, 0.035, 0.0), season);
}
