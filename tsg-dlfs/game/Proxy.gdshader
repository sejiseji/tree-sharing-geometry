shader_type spatial;
render_mode unshaded, cull_disabled;
uniform sampler2D baked_color : source_color, filter_nearest, repeat_disable;
void fragment(){
 vec4 c=texture(baked_color,UV);
 if(c.a<0.5) discard;
 ALBEDO=c.rgb;
}
