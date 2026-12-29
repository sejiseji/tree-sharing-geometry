shader_type spatial;
render_mode unshaded,cull_disabled;
varying float local_wz;
float lin(float c){return c<=0.04045?c/12.92:pow((c+0.055)/1.055,2.4);}
void vertex(){
 local_wz=(MODEL_MATRIX*vec4(VERTEX,1.0)).z;
}
void fragment(){
 float q=round(clamp((local_wz+8.0)/16.0,0.0,1.0)*65535.0);
 float hi=floor(q/256.0)/255.0;
 float lo=mod(q,256.0)/255.0;
 ALBEDO=vec3(lin(hi),lin(lo),0.0);
}
