shader_type spatial;
render_mode unshaded,cull_disabled;
uniform sampler2D baked_color : source_color, filter_nearest, repeat_disable;
uniform sampler2D baked_depth : filter_nearest, repeat_disable;
uniform float capture_z = 14.0;
uniform float plane_z = 0.0;
uniform vec2 plane_size=vec2(1.0);
uniform vec2 camera_shift=vec2(0.0);
float world_z_from(vec4 e){return 16.0*(round(e.r*255.0)*256.0+round(e.g*255.0))/65535.0-8.0;}
bool outside(vec2 uv){return any(lessThan(uv,vec2(0.0)))||any(greaterThan(uv,vec2(1.0)));}
void fragment(){
 vec2 uv=UV;
 // Fixed orientation, focal length, axial distance, static color. Approximate inverse warp.
 for(int i=0;i<3;i++){
  if(outside(uv))discard;
  vec4 e=texture(baked_depth,uv);
  if(e.a<0.5)break; // unseen samples cannot be reconstructed by this cache
  float z=world_z_from(e);
  float ratio=(capture_z-plane_z)/(capture_z-z)-1.0;
  uv=UV+vec2(camera_shift.x,-camera_shift.y)*ratio/plane_size;
 }
 if(outside(uv))discard;
 vec4 col=texture(baked_color,uv);
 vec4 encoded=texture(baked_depth,uv);
 if(col.a<0.5||encoded.a<0.5)discard;
 float wz=world_z_from(encoded);
 float vz=wz-capture_z;
 vec3 view_p=vec3(VERTEX.xy*(vz/VERTEX.z),vz);
 vec4 clip=PROJECTION_MATRIX*vec4(view_p,1.0);
 DEPTH=clamp(clip.z/clip.w,0.0,1.0);
 ALBEDO=col.rgb;
}
