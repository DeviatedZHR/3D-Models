using System;
using System.Linq;
using UnityEngine;
using UnityEngine.Rendering;
using UnityEngine.Rendering.Universal;
namespace Keystone41 {
 // Determine axis signs from the actual bind pose, never from a moving wrist.
 public struct Basis41 {
  public Vector3 right,front,up,origin;
  public Vector3 Convert(Vector3 p)=>right*p.x-front*p.y+up*p.z;
  public Vector3 Point(float[] p)=>origin+Convert(new Vector3(p[0],p[1],p[2]));
  public Quaternion Facing=>Quaternion.LookRotation(-front,up);
  public static Basis41 Bind(GameObject go){
   var nodes=go.GetComponentsInChildren<Transform>(true);
   Vector3 Bone(string key)=>nodes.Single(t=>t.name==key).position;
   Vector3 root=Bone("Root"),l=Bone("DEF-Wrist.L"),r=Bone("DEF-Wrist.R");
   Vector3 x=(l-r).normalized;
   Vector3 w=Vector3.ProjectOnPlane(.5f*(l+r)-root,x);
   Vector3 h=Vector3.ProjectOnPlane(Bone("DEF-Head")-root,x);
   Vector3 up=(h*.02285249f-w*.00399117f).normalized;
   Vector3 front=-Vector3.ProjectOnPlane(w,up).normalized;
   if(Mathf.Abs(h.magnitude-1.451926f)>.005f||front.sqrMagnitude<.9f||Vector3.Dot(up,Vector3.up)<.99f)
    throw new InvalidOperationException("Unexpected Keystone bind orientation or scale");
   return new Basis41{right=x,front=front,up=up,origin=root};
  }
 }
 [DefaultExecutionOrder(-950)]
 public sealed class KeystoneSpawn:MonoBehaviour {
  public bool showroom;
  public bool useFullImport;
  public KeystoneActor Actor {get;private set;}
  string issue;
  public static Camera CameraFor(Transform parent){
   var go=new GameObject("Inspection Camera");go.transform.SetParent(parent,false);
   var c=go.AddComponent<Camera>();c.clearFlags=CameraClearFlags.SolidColor;
   c.backgroundColor=new Color32(39,55,74,255);c.orthographic=true;c.nearClipPlane=.01f;c.farClipPlane=25f;
   c.allowHDR=false;c.allowMSAA=false;c.usePhysicalProperties=false;
   c.GetUniversalAdditionalCameraData().renderPostProcessing=false;return c;
  }
  public static Light Key(Transform parent){
   var go=new GameObject("Neutral D65");go.transform.SetParent(parent,false);
   var key=go.AddComponent<Light>();key.type=LightType.Directional;key.intensity=1;
   key.color=Color.white;key.shadows=LightShadows.None;return key;
  }
  void Awake(){
   string nameInResources="Keystone41/"+(useFullImport?"FullImport":"Actor");
   var prefab=Resources.Load<GameObject>(nameInResources);
   if(!prefab){issue="Missing "+nameInResources+". Run Tools > Keystone 41 > 1 Build and inspect Console.";Debug.LogError(issue);return;}
   Actor=Instantiate(prefab,transform,false).GetComponent<KeystoneActor>();Actor.Cache();
   if(!showroom)return;
   var view=gameObject.AddComponent<Showroom>();view.actor=Actor;
   view.basis=Basis41.Bind(Actor.subject);view.key=Key(transform);view.lens=CameraFor(transform);
   view.lens.tag="MainCamera";RenderSettings.sun=view.key;RenderSettings.ambientMode=AmbientMode.Flat;
   RenderSettings.ambientLight=new Color(.53f,.56f,.62f);RenderSettings.fog=false;
   gameObject.AddComponent<Benchmark41>();gameObject.AddComponent<Capture41>();
  }
  void OnGUI(){if(issue!=null)GUI.Box(new Rect(20,20,780,40),issue);}
 }
}
