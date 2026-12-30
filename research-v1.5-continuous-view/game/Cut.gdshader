shader_type spatial;
render_mode cull_disabled;
uniform sampler2D mask_atlas : source_color, filter_linear_mipmap, repeat_disable;
uniform float wind_clock=0.0;
uniform float height=10.0;
uniform float group_motion=1.0;
uniform float leaf_detail=1.0;
void vertex(){
 vec3 p=(MODEL_MATRIX*vec4(VERTEX,1.)).xyz;
 float h=clamp(VERTEX.y/height,0.,1.);float bend=h*h;
 float phase=wind_clock*1.35+p.x*.27+p.z*.19;
 float gust=.85+.32*sin(wind_clock*.7+.4);
 VERTEX.x+=bend*.24*gust*sin(phase);
 VERTEX.z+=bend*.09*gust*sin(phase*.71+.7);
 vec2 group=(UV2-vec2(.5))*30.;
 vec2 offset=MODEL_MATRIX[3].xz;
 float g=wind_clock*2.12+(group.x+offset.x)*.61+(-group.y+offset.y)*.49;
 VERTEX.x+=group_motion*bend*.065*sin(g);
 VERTEX.z+=group_motion*bend*.04*sin(g*.81+1.2);
 float f=wind_clock*6.1+p.x*2.5+p.y*3.1+p.z*1.9;
 VERTEX.x+=leaf_detail*UV.y*bend*.026*sin(f);
 VERTEX.y+=leaf_detail*UV.y*bend*.018*sin(f+1.1);
 VERTEX.z+=leaf_detail*UV.y*bend*.025*cos(f);
}
void fragment(){vec4 t=texture(mask_atlas,UV);ALBEDO=COLOR.rgb*mix(vec3(.75),vec3(1.),t.rgb);ROUGHNESS=.91;SPECULAR=.13;ALPHA=t.a;ALPHA_SCISSOR_THRESHOLD=.5;}
