// Isolated .NET tests. No Unity DLL; this does not import meshes, run the editor or validate Unity types.
using System;
using System.IO;
using System.Collections.Generic;
using System.Linq;
using System.Text.Json;
using System.Reflection;
namespace UnityEngine {
 public class Object {
  public string name;public HideFlags hideFlags;
  public static implicit operator bool(Object o)=>o!=null;
  public static T Instantiate<T>(T o) where T:Object => (T)o.MemberwiseClone();
  public static void DestroyImmediate(Object x){}
 }
 public enum HideFlags {None}
 public class Transform:Object {}
 public class Animator:Object {}
 public class GameObject:Object{
  public Transform transform=new Transform{name=""};
  public List<Object> contents=new List<Object>();
  public T[] GetComponentsInChildren<T>(bool all)=>contents.OfType<T>().ToArray();
 }
 public class Mesh:Object{public string[] keys;public int blendShapeCount=>keys.Length;public string GetBlendShapeName(int i)=>keys[i];}
 public class SkinnedMeshRenderer:Object{public Transform transform;public Mesh sharedMesh;}
 public class TextAsset:Object{public string text;}
 public static class Debug{public static void LogWarning(string msg){}}
 public static class JsonUtility{public static T FromJson<T>(string raw)=>JsonSerializer.Deserialize<T>(raw,new JsonSerializerOptions{IncludeFields=true});}
 public static class Mathf{public static float Abs(float x)=>Math.Abs(x);}
 public class AnimationClip:Object{public float frameRate,length;public bool humanMotion,legacy;public Dictionary<string,Keyframe[]> values=new Dictionary<string,Keyframe[]>();}
 public class AnimationCurve{public Keyframe[] keys;public AnimationCurve(params Keyframe[] list){keys=list;}}
 public struct Keyframe{public float time,value,inTangent,outTangent;public Keyframe(float t,float v,float m0,float m1){time=t;value=v;inTangent=m0;outTangent=m1;}}
}
namespace UnityEditor {
 using UnityEngine;
 using Object=UnityEngine.Object;
 [AttributeUsage(AttributeTargets.Method)]public class MenuItem:Attribute{public MenuItem(string s){}}
 public class AssetPostprocessor{protected string assetPath;protected object assetImporter;public virtual uint GetVersion()=>0;}
 public enum ModelImporterNormals{Import}
 public enum ModelImporterTangents{CalculateMikk}
 public enum ModelImporterSkinWeights{Custom}
 public enum ModelImporterMeshCompression{Off}
 public enum ModelImporterAnimationType{Generic}
 public enum ModelImporterAvatarSetup{CreateFromThisModel}
 public enum ModelImporterAnimationCompression{Off}
 public enum ModelImporterMaterialImportMode{ImportStandard}
 public enum ModelImporterMaterialName{BasedOnMaterialName}
 public enum ModelImporterMaterialLocation{InPrefab}
 public class ModelImporter{
  public float globalScale,minBoneWeight;public int maxBonesPerVertex;
  public bool useFileScale,bakeAxisConversion,preserveHierarchy,optimizeGameObjects,weldVertices,isReadable,importBlendShapes,optimizeMeshPolygons,optimizeMeshVertices,importAnimation,resampleCurves,importCameras,importLights;
  public string motionNodeName;
  public object importNormals,importBlendShapeNormals,importTangents,meshCompression,skinWeights,animationType,avatarSetup,animationCompression,materialImportMode,materialName,materialLocation;
 }
 public static class Selection{public static Object activeObject;}
 public static class AssetDatabase{
  public static List<AnimationClip> built=new List<AnimationClip>();public static GameObject target;
  public static Dictionary<string,AnimationClip> source=new Dictionary<string,AnimationClip>();
  public static string GetAssetPath(Object o)=>Keystone41.KeystoneClips.Source+"MorphCurves.json";
  public static T LoadAssetAtPath<T>(string path)where T:Object =>target as T;
  public static Object[] LoadAllAssetsAtPath(string path)=>new Object[]{source[Path.GetFileNameWithoutExtension(path)]};
  public static void CreateAsset(Object o,string path){built.Add((AnimationClip)o);}
  public static string GenerateUniqueAssetPath(string p)=>p;
  public static void SaveAssets(){}
 }
 public static class EditorUtility{public static void CopySerialized(Object a,Object b){}public static void SetDirty(Object o){}}
 public struct EditorCurveBinding{
  public string path,propertyName;public Type type;
  public static EditorCurveBinding FloatCurve(string p,Type k,string n)=>new EditorCurveBinding{path=p,type=k,propertyName=n};
 }
 public static class AnimationUtility{
  public static string CalculateTransformPath(Transform t,Transform root)=>t.name;
  public static EditorCurveBinding[] GetCurveBindings(AnimationClip c)=>AssetDatabase.target.contents.OfType<Transform>().Where(t=>t.name.StartsWith("Keystone/")).Select(t=>EditorCurveBinding.FloatCurve(t.name,typeof(Transform),"m_LocalPosition.x")).ToArray();
  public static AnimationCurve GetEditorCurve(AnimationClip c,EditorCurveBinding b)=>new AnimationCurve(new Keyframe(0,0,0,0),new Keyframe(c.length,1,0,0));
  public static void SetEditorCurve(AnimationClip c,EditorCurveBinding b,AnimationCurve a){
   if(b.type==typeof(SkinnedMeshRenderer))c.values.Add(b.path+"/"+b.propertyName,a.keys);
   c.length=Math.Max(c.length,a.keys.Last().time);
  }
  public static void SetEditorCurves(AnimationClip c,EditorCurveBinding[] b,AnimationCurve[] a){for(int i=0;i<a.Length;i++)SetEditorCurve(c,b[i],a[i]);}
 }
}
public static class ClipUnit41 {
 public static string Test(){
  const string folder=Keystone41.KeystoneClips.Source;
  var m=Keystone41.KeystoneClips.Read();
  var target=new UnityEngine.GameObject();
  foreach(string row in File.ReadAllLines(folder+"Skeleton.csv").Skip(1))target.contents.Add(new UnityEngine.Transform{name="Keystone/"+row.Split(',')[0]});
  foreach(var g in File.ReadAllLines(folder+"Shapes.csv").Skip(1).Select(x=>x.Split(',')).GroupBy(x=>x[0])){
   var t=new UnityEngine.Transform{name=g.Key};target.contents.Add(t);
   target.contents.Add(new UnityEngine.SkinnedMeshRenderer{name=g.Key,transform=t,sharedMesh=new UnityEngine.Mesh{keys=g.Select(r=>"Keys."+r[1]).ToArray()}});
  }
  UnityEditor.AssetDatabase.target=target;
  UnityEditor.Selection.activeObject=new UnityEngine.TextAsset{name="MorphCurves",text=File.ReadAllText(folder+"MorphCurves.json")};
  foreach(var take in m.clips)UnityEditor.AssetDatabase.source.Add(take.name,new UnityEngine.AnimationClip{name=take.name,frameRate=24,length=take.Length});
  typeof(KeystoneV40.KeystoneClips).GetMethod("Create",BindingFlags.Static|BindingFlags.NonPublic).Invoke(null,null);
  int n=0,negative=0;
  foreach(var t in m.clips){
   var prev=UnityEditor.AssetDatabase.built.Single(c=>c.name==t.name);
   var c=Keystone41.KeystoneClips.Build(target,t,m);
   if(prev.values.Count!=c.values.Count || c.values.Count!=(t.Independent?0:378))throw new Exception(t.name);
   foreach(var row in m.tracks){
    if(t.Independent)continue;
    string key=row.renderer+"/blendShape.Keys."+row.key;
    var a=prev.values[key];var b=c.values[key];
    if(b.Length!=t.Count||a.Length!=b.Length)throw new Exception(key);
    for(int i=0;i<b.Length;i++){
     var z=b[i];
     if(z.value!=a[i].value||z.value!=row.percent[t.first-m.start+i]||Math.Abs(z.time*24f-i)>.0001f)throw new Exception(key);
     if(i+1<b.Length && Math.Abs(z.outTangent-b[i+1].inTangent)>.00001f)throw new Exception("tangent");
     n++;if(z.value<0)negative++;
    }
   }
  }
  return "Roslyn + mock Unity data types, V40 and V41 original adapter methods. Signed keys checked = "+n+", negative = "+negative+", independent clips = 2. No Unity editor, real FBX, actual curve sampling or player ran in this unit test.";
 }
}
