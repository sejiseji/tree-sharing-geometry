shader_type spatial;
render_mode cull_disabled;
uniform float wind_clock=0.0;
uniform float height=10.0;
uniform float group_motion=1.0;
uniform float leaf_detail=1.0;
uniform sampler2D phase_atlas : filter_nearest, repeat_disable;
uniform vec4 temporal_phase = vec4(0.,1.,0.,1.);
void vertex(){
 vec3 p=(MODEL_MATRIX*vec4(VERTEX,1.)).xyz;
 float h=clamp(VERTEX.y/height,0.,1.);float bend=h*h;
 float phase=wind_clock*1.35+p.x*.27+p.z*.19;
 float gust=.85+.32*sin(wind_clock*.7+.4);
 VERTEX.x+=bend*.24*gust*sin(phase);
 VERTEX.z+=bend*.09*gust*sin(phase*.71+.7);
 vec4 spatial=texelFetch(phase_atlas,ivec2(int(round(UV2.x)),0),0);
 float gx=temporal_phase.x*spatial.y+temporal_phase.y*spatial.x;
 float gz=temporal_phase.z*spatial.w+temporal_phase.w*spatial.z;
 VERTEX.x+=group_motion*bend*.065*gx;
 VERTEX.z+=group_motion*bend*.04*gz;
 float f=wind_clock*6.1+p.x*2.5+p.y*3.1+p.z*1.9;
 VERTEX.x+=leaf_detail*UV.y*bend*.026*sin(f);
 VERTEX.y+=leaf_detail*UV.y*bend*.018*sin(f+1.1);
 VERTEX.z+=leaf_detail*UV.y*bend*.025*cos(f);
}
void fragment(){ALBEDO=COLOR.rgb;ROUGHNESS=.91;SPECULAR=.13;}
