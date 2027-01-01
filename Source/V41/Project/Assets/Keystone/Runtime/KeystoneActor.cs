using System;
using System.Collections.Generic;
using System.Linq;
using UnityEngine;

namespace Keystone41 {
 [Serializable] public sealed class Motion {
  public string title; public AnimationClip clip; public int first,last;
  public int Frames => last-first+1;
 }
 // Diagnostic player. Sample local bones, signed muscle corrections and face in one time domain.
 // Never mirror Root into the parent or run an Animator controller simultaneously.
 [DisallowMultipleComponent]
 public sealed class KeystoneActor:MonoBehaviour {
  public GameObject subject;
  public Motion[] motions;
  public Transform pelvis,head,rootMotion;
  public LookSwitch materials;
  public int index;
  public bool playing=true, loop=true;
  [Range(.1f,1f)] public float speed=1;
  [Range(0f,1f)] public float blink,smile,joy,surprise,doubt,focus,aa,ee,oh;
  [Range(-1f,1f)] public float gazeX,gazeY;
  public bool faceOverride;
  public float TimeSeconds { get; private set; }
  public Motion Current => motions[index];
  public int Frame => Current.first+Mathf.Clamp(Mathf.FloorToInt(TimeSeconds*24f+.0001f),0,Current.Frames-1);
  public event Action<int,float> Sampled;
  struct Pose {
   public Transform t; public Vector3 p,s; public Quaternion q;
   public void Restore(){t.SetLocalPositionAndRotation(p,q);t.localScale=s;}
  }
  struct Blend {public SkinnedMeshRenderer r;public int i;public string key;public float neutral;}
  Pose[] bind; Blend[] shapes; Blend[] face;
  public bool Ready=>subject && motions!=null && motions.Length>0;
  public void Cache(){
   if(bind!=null||!Ready)return;
   foreach(var a in subject.GetComponentsInChildren<Animator>(true)){a.enabled=false;a.applyRootMotion=false;}
   bind=subject.GetComponentsInChildren<Transform>(true).Select(t=>new Pose{t=t,p=t.localPosition,q=t.localRotation,s=t.localScale}).ToArray();
   var rows=new List<Blend>();
   foreach(var r in subject.GetComponentsInChildren<SkinnedMeshRenderer>(true)){
    r.updateWhenOffscreen=true;
    r.quality=SkinQuality.Bone4;
    for(int i=0;i<r.sharedMesh.blendShapeCount;i++)rows.Add(new Blend{r=r,i=i,key=Names.Short(r.sharedMesh.GetBlendShapeName(i)),neutral=r.GetBlendShapeWeight(i)});
   }
   shapes=rows.ToArray();face=shapes.Where(b=>!b.key.StartsWith("Fit_",StringComparison.Ordinal)).ToArray();
  }
  void Start(){if(Ready){Cache();Select(index);}}
  public void Restore(){
   Cache();if(bind==null)return;
   foreach(var b in bind)b.Restore();
   foreach(var b in shapes)b.r.SetBlendShapeWeight(b.i,b.neutral);
  }
  public void Select(int i){
   Restore();index=Mathf.Clamp(i,0,motions.Length-1);TimeSeconds=0;
   ResetExpression();Evaluate();
  }
  public void Seek(int localFrame){
   playing=false;
   TimeSeconds=Mathf.Clamp(localFrame,0,Current.Frames-1)/24f;
   Evaluate();
  }
  public void ResetExpression(){
   blink=smile=joy=surprise=doubt=focus=aa=ee=oh=gazeX=gazeY=0;
   faceOverride=false;
  }
  float FaceValue(string k){
   switch(k){
    case "Blink":return blink;case "HappyLid":return joy*blink;
    case "LidArc":return 1-Mathf.Abs(2*blink-1);
    case "LookRight":return Mathf.Max(0,gazeX);case "LookLeft":return Mathf.Max(0,-gazeX);
    case "LookDown":return Mathf.Max(0,-gazeY);case "LookUp":return Mathf.Max(0,gazeY);
    case "Smile":return smile;case "Joy":return joy;case "Doubt":return doubt;
    case "Surprise":return surprise;case "Focus":return focus;
    case "Aa":return aa;case "Ee":return ee;case "Oh":return oh;default:return 0;
   }
  }
  public void Evaluate(){
   Cache();if(!Ready)return;
   // Reset all manual channels before re-evaluating to avoid carrying look or phoneme values.
   foreach(var b in face)b.r.SetBlendShapeWeight(b.i,b.neutral);
   if(Current.clip)Current.clip.SampleAnimation(subject,Mathf.Min(TimeSeconds,Current.clip.length));
   if(faceOverride)foreach(var b in face)b.r.SetBlendShapeWeight(b.i,100f*FaceValue(b.key));
   if(materials)materials.RefreshHead();
   Sampled?.Invoke(Frame,TimeSeconds);
  }
  void Update(){
   if(!Ready||!playing||!Current.clip)return;
   TimeSeconds+=Time.unscaledDeltaTime*speed;
   float span=Current.Frames/24f;
   if(TimeSeconds>=span){if(loop)TimeSeconds%=span;else{TimeSeconds=(Current.Frames-1)/24f;playing=false;}}
   Evaluate();
  }
 }
 // This interface reserves explicitly disjoint simulation ownership. No additional forces are enabled.
 public interface ISecondaryMotion41 {
  bool AcceptsUnbakedChain(Transform anchor,string[] affectedBlendShapes);
  void ResetAtBindPose();
  void Step(float seconds);
 }
}
