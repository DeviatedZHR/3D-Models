using System;
using System.Collections;
using System.Collections.Generic;
using System.IO;
using System.Linq;
using UnityEngine;
using UnityEngine.Rendering;
using UnityEngine.Rendering.Universal;
namespace Keystone41 {
 [RequireComponent(typeof(Showroom))]
 public sealed class Capture41:MonoBehaviour {
  [Serializable] public class Shot {
   public int frame,width,height;
   public float[] position,target,up;
   public float height_m;
  }
  [Serializable] public class Table {public Shot[] views;}
  bool busy;Showroom view;
  static Shot[] Plan(string name){
   var data=Resources.Load<TextAsset>("Keystone41/Views/"+name);
   if(!data)throw new FileNotFoundException(name);
   return JsonUtility.FromJson<Table>(data.text).views;
  }
  void Start(){
   view=GetComponent<Showroom>();
   if(Environment.GetCommandLineArgs().Contains("-keystoneCapture"))Begin(true);
  }
  void Update(){
   if(Input.GetKeyDown(KeyCode.P))Begin(Input.GetKey(KeyCode.LeftShift)||Input.GetKey(KeyCode.RightShift));
  }
  void Begin(bool all){
   if(!busy && view && view.actor && !GetComponent<Benchmark41>().active)StartCoroutine(Render(all));
  }
  static void Save(Camera c,string file,int w,int h){
   var request=new UniversalRenderPipeline.SingleCameraRequest();
   if(!RenderPipeline.SupportsRenderRequest(c,request))throw new NotSupportedException("Needs Universal RP");
   var rt=RenderTexture.GetTemporary(w,h,24,RenderTextureFormat.ARGB32,RenderTextureReadWrite.sRGB);
   var px=new Texture2D(w,h,TextureFormat.RGB24,false,false);var prior=RenderTexture.active;
   try{
    c.aspect=w/(float)h;
    request.destination=rt;RenderPipeline.SubmitRenderRequest(c,request);
    RenderTexture.active=rt;px.ReadPixels(new Rect(0,0,w,h),0,0,false);px.Apply(false,false);
    Color32[] a=px.GetPixels32(); int changed=0,magenta=0;
    for(int i=0;i<a.Length;i+=29){
     if(a[i].r>248 && a[i].b>248 && a[i].g<6)magenta++;
     if(a[i].r!=a[0].r||a[i].b!=a[0].b||a[i].g!=a[0].g)changed++;
    }
    if(changed<50||magenta>3)throw new InvalidDataException("Empty frame or possible shader failure "+file);
    File.WriteAllBytes(file,px.EncodeToPNG());
   }finally{RenderTexture.active=prior;RenderTexture.ReleaseTemporary(rt);Destroy(px);}
  }
  void Point(Camera cam,Shot s){
   var z=view.basis;Vector3 p=z.Point(s.position),t=z.Point(s.target);
   cam.transform.SetPositionAndRotation(p,Quaternion.LookRotation(t-p,z.Convert(new Vector3(s.up[0],s.up[1],s.up[2]))));
   cam.orthographicSize=s.height_m*.5f;
  }
  IEnumerator Render(bool all){
   busy=true;yield return null;yield return null;
   var a=view.actor;int original=a.index,local=a.Frame-a.Current.first,li=view.lightIndex;
   bool run=a.playing,ui=view.showUI,style=a.materials.Stylized;
   string root=Application.isEditor?Path.GetFullPath("K41_Results"):Path.Combine(Application.persistentDataPath,"Keystone41");
   string dir=Path.Combine(root,"Capture-"+DateTime.UtcNow.ToString("yyyyMMdd-HHmmss"));
   Directory.CreateDirectory(dir);
   var cam=KeystoneSpawn.CameraFor(transform);cam.enabled=false;
   try{
    view.enabled=false;view.showUI=false;GetComponent<Benchmark41>().enabled=false;
    a.playing=false;
    var poses=Plan("Views");var close=Plan("Close");var seq=Plan("Sequence");
    if(seq.Length!=576)throw new InvalidDataException("Expected 576 shots");
    File.WriteAllText(Path.Combine(dir,"Session.txt"),Application.unityVersion+" "+SystemInfo.graphicsDeviceName+"\n"+GraphicsSettings.currentRenderPipeline+" "+QualitySettings.activeColorSpace+"\nBind = Keystone; 701..1276 = Full clip on Keystone; 1344 = HoldShuffle, no Fit.\n");
    foreach(var section in new[]{"Frames","Detail","Angles","Sequence"}){
     if(section=="Sequence"&&!all)continue;
     var plan=section=="Frames"?poses:section=="Detail"?close:section=="Sequence"?seq:Plan("Angles");
     Directory.CreateDirectory(Path.Combine(dir,section));int index=0;
     foreach(var s in plan){
      int which=s.frame==1?1:s.frame>=1301?Array.FindIndex(a.motions,t=>t.title=="HoldShuffle"):0;
      if(which<0||which>=a.motions.Length)throw new InvalidOperationException("Use the Actor prefab for capture");
      if(index==0||a.index!=which)a.Select(which);
      a.Seek(s.frame-a.Current.first);
      if(a.Frame!=s.frame)throw new InvalidDataException("Timeline mismatch F"+s.frame);
      Point(cam,s);
      if(Vector3.Dot(cam.transform.right,view.basis.right)<-.1f&&section=="Frames"&&s.frame==1)throw new InvalidDataException("Unexpected mirrored front view");
      string stem=Path.Combine(dir,section,(section=="Angles"?index.ToString("D2")+"_":"")+"C_"+s.frame.ToString("D4"));
      int conditions=section=="Angles"?4:section=="Sequence"?1:2;
      for(int k=0;k<conditions;k++){
       view.SetLight(k<2?0:k-1);a.materials.SetStyle(k!=1);
       a.materials.RefreshHead();
       Save(cam,stem+new[]{"","_Base","_Side","_Back"}[k]+".png",s.width,s.height);
      }
      index++;yield return null;
     }
    }
    File.WriteAllText(Path.Combine(dir,"Complete.txt"),all?"Full 576 / 24Hz":"Stills only");
    Debug.Log("URP capture "+dir);
   }finally{
    Destroy(cam.gameObject);a.Select(original);a.Seek(local);a.playing=run;
    a.materials.SetStyle(style);view.SetLight(li);view.showUI=ui;view.enabled=true;
    GetComponent<Benchmark41>().enabled=true;busy=false;
   }
  }
 }
}
