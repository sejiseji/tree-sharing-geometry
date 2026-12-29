shader_type spatial;
render_mode unshaded,cull_disabled;
uniform sampler2D baked_color : source_color, filter_nearest, repeat_disable;
uniform sampler2D baked_depth : filter_nearest, repeat_disable;
uniform float capture_z = 14.0;
void fragment(){
 vec4 color=texture(baked_color,UV);
 if(color.a<0.5) discard;
 vec4 encoded=texture(baked_depth,UV);
 if(encoded.a<0.5) discard;
 float code=round(encoded.r*255.0)*256.0+round(encoded.g*255.0);
 float wz=16.0*code/65535.0-8.0;
 // Fixed pose, rays through plane fragment. Mobile/Metal reverse-Z projection yields [0,1].
 float vz=wz-capture_z;
 vec3 view_p=vec3(VERTEX.xy*(vz/VERTEX.z),vz);
 vec4 clip=PROJECTION_MATRIX*vec4(view_p,1.0);
 DEPTH=clamp(clip.z/clip.w,0.0,1.0);
 ALBEDO=color.rgb;
}
