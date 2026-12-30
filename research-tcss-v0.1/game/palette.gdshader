shader_type spatial;
render_mode cull_disabled, diffuse_burley, specular_disabled;
uniform sampler2D palette : source_color, filter_nearest, repeat_disable;
void fragment() {
    ALBEDO = texture(palette,vec2(UV.x,0.5)).rgb;
    ROUGHNESS = 0.95;
}
