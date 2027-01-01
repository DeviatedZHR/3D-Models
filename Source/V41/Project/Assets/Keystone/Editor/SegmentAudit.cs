using System;
using System.IO;
using System.Linq;
using System.Collections.Generic;
using System.Globalization;
using UnityEditor;
using UnityEngine;
using Object=UnityEngine.Object;
namespace Keystone41 {
 public static class SegmentAudit {
  static string N(double d)=>d.ToString("0.######",CultureInfo.InvariantCulture);
  static float Flat(Vector3 d)=>new Vector2(d.x,d.z).magnitude;
  // Test actual renderer output, including skin scale. Never match to the nearest posed vertex.
  static void CheckIdentity(Mesh x, Mesh y,string name) {
   var a=x.vertices;var b=y.vertices;
   if(a.Length!=b.Length||x.blendShapeCount!=y.blendShapeCount)throw new InvalidDataException("Mesh identity "+name);
   for(int i=0;i<a.Length;i++)if((a[i]-b[i]).sqrMagnitude>1e-10f)throw new InvalidDataException("Different local vertex order "+name+"; compare each against bind-space reference.");
  }
  static float Slip(Vector3[] old,Vector3[] now) {
   if(old==null)return -1;
   var steps=new List<float>();
   for(int i=0;i<old.Length;i++)if(old[i].y<=.005f && now[i].y<=.005f)steps.Add(1000*Flat(now[i]-old[i]));
   if(steps.Count<4)return -1;steps.Sort();return .5f*(steps[steps.Count/2]+steps[(steps.Count-1)/2]);
  }
  public static void Execute(string dir){
   var model=ProjectSetup.Spawn("Keystone");var src=ProjectSetup.Spawn("Full");
   var ma=new Mesh();var mb=new Mesh();var problems=new List<string>();var output=new List<string>{"clip,source_frame,root_difference_mm,rms_mm,peak_mm,worst_object,shape_peak_pct,hand_peak_mm,sleeve_peak_mm,foot_L_mm,foot_R_mm,slide_L_mm,slide_R_mm"};
   var status=new List<string>{"Generic, 24 Hz. Slide = median planar advance per sample of at least 4 common sole vertices <=5 mm above floor. -1 = unknown."};
   try{
    var lib=KeystoneClips.Read();var clip=KeystoneClips.ReadClip("Full",576);
    var a=KeystoneClips.Skins(src);var b=KeystoneClips.Skins(model);var r0=ProjectSetup.Bone(src,"Root");var r1=ProjectSetup.Bone(model,"Root");
    var player=model.AddComponent<KeystoneActor>();player.subject=model;
    player.motions=lib.clips.Select(t=>new Motion{title=t.name,clip=AssetDatabase.LoadAssetAtPath<AnimationClip>(ProjectSetup.Generated+t.name+".anim"),first=t.first,last=t.last}).ToArray();
    player.Cache();var slots=new Dictionary<string,int[]>();
    foreach(var x in a){
     Mesh sm=x.Value.sharedMesh,tm=b[x.Key].sharedMesh;
     CheckIdentity(sm,tm,x.Key);
     slots[x.Key]=Enumerable.Range(0,sm.blendShapeCount).Select(i=>KeystoneClips.Morph(tm,Names.Short(sm.GetBlendShapeName(i)))).ToArray();
    }
    var p=new List<Vector3>();var q=new List<Vector3>();
    for(int j=0;j<lib.clips.Length;j++){
     var t=lib.clips[j];if(!player.motions[j].clip)throw new FileNotFoundException(t.name);
     // Deliberately prime a signed correction and a facial override, then switch through the production code.
     player.faceOverride=true;player.blink=1;
     foreach(var sk in b.Values)if(sk.sharedMesh.blendShapeCount>0)sk.SetBlendShapeWeight(0,-71);
     player.Select(j);
     if(player.faceOverride||player.blink!=0)problems.Add(t.name+" expression not released");
     Vector3 start=r1.position;Vector3[][] last={null,null};double worst=0;float morphError=0;
     for(int f=0;f<t.Count;f++){
      player.Seek(f);int frame=t.first+f;
      if(!t.Independent)clip.SampleAnimation(src,(frame-lib.start)/24f);
      double ss=0;int nv=0;float max=0,dm=0,hands=0,sleeves=0;string label="";float[] foot={0,0},slide={-1,-1};
      foreach(var kv in b){
       string name=kv.Key;var br=kv.Value;var ar=a[name];
       br.BakeMesh(mb,false);mb.GetVertices(q);var bm=br.localToWorldMatrix;
       int ix=name=="Game_0962"?0:name=="Game_0964"?1:-1;
       if(ix>=0){
        var now=new Vector3[q.Count];foot[ix]=float.PositiveInfinity;
        for(int n=0;n<q.Count;n++){now[n]=bm.MultiplyPoint3x4(q[n]);foot[ix]=Mathf.Min(foot[ix],1000*now[n].y);}
        slide[ix]=Slip(last[ix],now);last[ix]=now;
       }
       for(int k=0;k<slots[name].Length;k++){
        float expected=t.Independent?0:ar.GetBlendShapeWeight(k);
        dm=Mathf.Max(dm,Mathf.Abs(expected-br.GetBlendShapeWeight(slots[name][k])));
       }
       if(t.Independent)continue;
       ar.BakeMesh(ma,false);ma.GetVertices(p);var am=ar.localToWorldMatrix;
       float part=0;
       for(int n=0;n<p.Count;n++){
        var d=am.MultiplyPoint3x4(p[n])-bm.MultiplyPoint3x4(q[n]);
        double e=d.sqrMagnitude*1000000d;ss+=e;nv++;part=Mathf.Max(part,(float)e);
       }
       part=Mathf.Sqrt(part);
       if(part>max){label=name;max=part;}
       if(name=="Game_0844"||name=="Game_0848")hands=Mathf.Max(hands,part);
       if(name=="Game_0941"||name=="Game_0942")sleeves=Mathf.Max(sleeves,part);
      }
      float rd=(r0.position-r1.position).magnitude*1000;
      string geom=t.Independent?",,,,":N(rd)+","+N(Math.Sqrt(ss/nv))+","+N(max)+","+label+",";
      output.Add(t.name+","+frame+","+geom+N(dm)+","+(t.Independent?",":N(hands)+","+N(sleeves))+","+N(foot[0])+","+N(foot[1])+","+N(slide[0])+","+N(slide[1]));
      worst=Math.Max(worst,max);morphError=Mathf.Max(morphError,dm);
      if(!t.Independent&&rd>.5f)problems.Add(t.name+" Root drift F"+frame);
     }
     float distance=Flat(r1.position-start);
     status.Add(t.name+" displacement_m="+N(distance)+" peak_mm="+(t.Independent?"NA":N(worst))+" shape_pct="+N(morphError));
     if(worst>.5||morphError>.06f||t.name=="Walk"&&Mathf.Abs(distance-5.474555f)>.003f)problems.Add(t.name+" out of tolerance");
    }
   }finally{
    Object.DestroyImmediate(ma);Object.DestroyImmediate(mb);Object.DestroyImmediate(model);Object.DestroyImmediate(src);
    File.WriteAllLines(Path.Combine(dir,"Segments.csv"),output);File.WriteAllLines(Path.Combine(dir,"Transitions.txt"),status.Concat(problems));
   }
   if(problems.Count>0)throw new InvalidDataException(string.Join(", ",problems.Take(8)));
  }
 }
}
