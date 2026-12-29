shader_type spatial;
render_mode cull_disabled;
uniform float wind_clock = 0.0;
instance uniform float wind_detail = 1.0;
void vertex() {
 vec3 p = (MODEL_MATRIX * vec4(VERTEX, 1.0)).xyz;
 float h = clamp(VERTEX.y / 9.6, 0.0, 1.0);
 float bend = h * h;
 float base_phase = wind_clock * 1.35 + p.x * 0.27 + p.z * 0.19;
 // One shared spatial field for wood and foliage; phase never depends on LOD.
 VERTEX.x += bend * 0.18 * sin(base_phase);
 VERTEX.z += bend * 0.065 * sin(base_phase * 0.71 + 0.7);
 if (wind_detail > 0.0) {
  float detail_phase = wind_clock * 3.2 + p.y * 1.65 + p.x * 0.87 + p.z * 0.62;
  VERTEX.x += wind_detail * bend * 0.022 * sin(detail_phase);
  VERTEX.z += wind_detail * bend * 0.012 * sin(detail_phase + 1.2);
 }
}
void fragment() {
 ALBEDO = COLOR.rgb;
 ROUGHNESS = 0.91;
 SPECULAR = 0.13;
}
