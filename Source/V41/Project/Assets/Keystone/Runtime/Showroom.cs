using System;
using UnityEngine;
namespace Keystone41 {
 [DefaultExecutionOrder(1200)]
 public sealed class Showroom:MonoBehaviour {
  public KeystoneActor actor;
  public Camera lens; public Basis41 basis;
  public Light key;
  public bool showUI=true;
  public float azimuth=3,elevation=4,zoom=1.05f;
  public int framing,lightIndex;
  static readonly string[] Views={"Full","Bust","Face"}, Lamps={"Front","Side","Back","Soft"};
  static readonly string[] Expressions={"Take","Neutral","Smile","Joy","Doubt","Focus","Surprise","Blink","Aa","Ee","Oh"};
  int expression;
  bool dragging;
  Vector3 drag;
  GUIStyle text,brand;
  void Start(){
   QualitySettings.vSyncCount=0;Application.targetFrameRate=-1;
   SetLight(0);
  }
  public void SetView(int i){
   framing=i;zoom=i==0?1.09f:i==1?.53f:.232f;azimuth=3;elevation=3;
  }
  public void SetLight(int id){
   lightIndex=id;
   Vector3 d=id==0?new Vector3(.23f,.55f,-1f):id==1?new Vector3(-.98f,.36f,-.12f):id==2?new Vector3(.27f,.4f,1f):new Vector3(.8f,.85f,-.8f);
   key.transform.rotation=Quaternion.LookRotation(basis.Facing*(-d.normalized),basis.up);key.color=id==3?new Color(1,.925f,.82f):Color.white;
   key.intensity=id==3?.96f:1;
  }
  public void SetFace(int i){
   expression=i;actor.ResetExpression();actor.faceOverride=i!=0;
   switch(i){
    case 2:actor.smile=.82f;break;case 3:actor.joy=.9f;actor.smile=.3f;break;
    case 4:actor.doubt=.9f;break;case 5:actor.focus=.88f;break;case 6:actor.surprise=.86f;break;
    case 7:actor.blink=1;break;case 8:actor.aa=.85f;break;case 9:actor.ee=.85f;break;case 10:actor.oh=.85f;break;
   }
   actor.Evaluate();
  }
  public void ToggleLook(){actor.materials.SetStyle(!actor.materials.Stylized);}
  void Update(){
   if(!actor||!actor.Ready)return;
   if(Input.GetKeyDown(KeyCode.Tab))showUI=!showUI;
   if(Input.GetKeyDown(KeyCode.Space))actor.playing=!actor.playing;
   if(Input.GetKeyDown(KeyCode.LeftArrow))actor.Seek(actor.Frame-actor.Current.first-1);
   if(Input.GetKeyDown(KeyCode.RightArrow))actor.Seek(actor.Frame-actor.Current.first+1);
   if(Input.GetKeyDown(KeyCode.M))ToggleLook();
   if(Input.GetKeyDown(KeyCode.L))SetLight((lightIndex+1)%4);
   if(Input.GetKeyDown(KeyCode.V))SetView((framing+1)%3);
   if(Input.GetKeyDown(KeyCode.R))SetView(framing);
   if(Input.GetKeyDown(KeyCode.B))GetComponent<Benchmark41>()?.Begin();
   if(Input.GetMouseButtonDown(0)&&(!showUI||Input.mousePosition.x>300)&&Input.mousePosition.y>80){dragging=true;drag=Input.mousePosition;}
   if(!Input.GetMouseButton(0))dragging=false;
   if(dragging){var delta=Input.mousePosition-drag;drag=Input.mousePosition;azimuth+=delta.x*.24f;elevation=Mathf.Clamp(elevation-delta.y*.2f,-22,54);}
   zoom=Mathf.Clamp(zoom*Mathf.Exp(-Input.mouseScrollDelta.y*.12f),.135f,2.1f);
  }
  void LateUpdate(){
   if(!actor||!actor.Ready||!lens)return;
   var cen=actor.pelvis.position;
   if(framing==0)cen.y=.855f;
   else if(framing==1)cen=Vector3.Lerp(actor.pelvis.position,actor.head.position,.64f);
   else cen=actor.head.position+Vector3.up*.045f;
   var q=basis.Facing*Quaternion.Euler(elevation,azimuth,0);
   lens.transform.SetPositionAndRotation(cen-q*Vector3.forward*3.2f,q);
   lens.orthographic=true;lens.orthographicSize=zoom;
   if(showUI && lens.aspect>1.3f)lens.transform.position-=lens.transform.right*(zoom*lens.aspect*255f/Screen.width);
  }
  void OnGUI(){
   if(!showUI||!actor||!actor.Ready)return;
   if(text==null){text=new GUIStyle(GUI.skin.label){fontSize=13};text.normal.textColor=new Color(.74f,.83f,.95f);brand=new GUIStyle(text){fontSize=18,fontStyle=FontStyle.Bold};brand.normal.textColor=new Color(.53f,.96f,.87f);}
   float k=Mathf.Clamp(Screen.height/910f,.66f,1.38f);GUI.matrix=Matrix4x4.Scale(new Vector3(k,k,1));float w=Screen.width/k,h=Screen.height/k;
   GUI.color=new Color(.047f,.08f,.14f,.96f);GUI.DrawTexture(new Rect(0,0,246,h),Texture2D.whiteTexture);GUI.color=Color.white;
   GUILayout.BeginArea(new Rect(15,16,216,h-22));
   GUILayout.Label("KEYSTONE    /    41",brand);GUILayout.Label("LOD 0     •     Generic     •     24 fps",text);
   GUILayout.Space(12);GUILayout.Label("MOTION",text);
   for(int j=0;j<actor.motions.Length;j++){
    GUI.backgroundColor=j==actor.index?new Color(.38f,.92f,.81f):new Color(.45f,.57f,.72f);
    if(GUILayout.Button(actor.motions[j].title,GUILayout.Height(24))){expression=0;actor.Select(j);}
   }
   GUI.backgroundColor=Color.white;GUILayout.Space(9);
   int view=GUILayout.Toolbar(framing,Views);if(view!=framing)SetView(view);
   int li=GUILayout.SelectionGrid(lightIndex,Lamps,2);if(li!=lightIndex)SetLight(li);
   if(GUILayout.Button(actor.materials.Stylized?"Look     /     Toon":"Look     /     Base"))ToggleLook();
   GUILayout.Space(8);GUILayout.Label("EXPRESSION",text);int exp=GUILayout.SelectionGrid(expression,Expressions,3);if(exp!=expression)SetFace(exp);
   float gx=Slider("Gaze X",actor.gazeX,-1,1),gy=Slider("Gaze Y",actor.gazeY,-1,1),b=Slider("Blink",actor.blink,0,1);
   if(gx!=actor.gazeX||gy!=actor.gazeY||b!=actor.blink){actor.gazeX=gx;actor.gazeY=gy;actor.blink=b;actor.faceOverride=true;if(expression==0)expression=1;actor.Evaluate();}
   GUILayout.Space(8);GUILayout.Label("Drag orbit   /   Wheel zoom\nV  view     M  look     L  light\nP  capture     B  benchmark",text);
   GUILayout.EndArea();
   GUILayout.BeginArea(new Rect(264,h-60,Mathf.Max(260,w-285),54));GUILayout.BeginHorizontal();
   if(GUILayout.Button(actor.playing?"Pause":"Play",GUILayout.Width(70)))actor.playing=!actor.playing;
   if(GUILayout.Button("<",GUILayout.Width(28)))actor.Seek(actor.Frame-actor.Current.first-1);
   if(GUILayout.Button(">",GUILayout.Width(28)))actor.Seek(actor.Frame-actor.Current.first+1);
   if(GUILayout.Button(actor.speed.ToString("0.##")+"x",GUILayout.Width(47)))actor.speed=actor.speed==1?.5f:actor.speed==.5f?.25f:1;
   GUILayout.Label("F"+actor.Frame+"  /  "+actor.Current.last,text,GUILayout.Width(126));
   int local=actor.Frame-actor.Current.first;
   int next=Mathf.RoundToInt(GUILayout.HorizontalSlider(local,0,Mathf.Max(1,actor.Current.Frames-1)));
   if(next!=local)actor.Seek(next);
   GUILayout.EndHorizontal();GUILayout.EndArea();
  }
  float Slider(string label,float v,float min,float max){
   GUILayout.BeginHorizontal();GUILayout.Label(label,text,GUILayout.Width(62));float next=GUILayout.HorizontalSlider(v,min,max);GUILayout.EndHorizontal();return next;
  }
 }
}
