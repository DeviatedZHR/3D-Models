// Editor utility for Unity 6. Only writes new .anim files when the menu is invoked.
// Select MorphCurves.json; animate the outer Keystone prefab (not its Root bone).
#if UNITY_EDITOR
using UnityEngine;
using UnityEditor;
using System;
using System.IO;
using System.Linq;
using System.Collections.Generic;
namespace KeystoneV40 {
public static class KeystoneClips {
 [Serializable] class Track { public string renderer,key; public float[] percent; }
 [Serializable] class Take { public string name; public int first,last; }
 [Serializable] class Table { public Track[] tracks; public Take[] clips; public int fps,start; }
 [MenuItem("Tools/Keystone/Build clips from selected MorphCurves")]
 static void Create() {
  var text=Selection.activeObject as TextAsset;
  if(text==null || text.name!="MorphCurves")throw new InvalidOperationException("Select MorphCurves.json");
  var data=JsonUtility.FromJson<Table>(text.text);
  var folder=Path.GetDirectoryName(AssetDatabase.GetAssetPath(text)).Replace('\\','/');
  var root=AssetDatabase.LoadAssetAtPath<GameObject>(folder+"/Keystone.fbx");
  if (!root || data==null || data.fps!=24)throw new InvalidOperationException("Require Keystone.fbx and 24 fps table");
  var paths=root.GetComponentsInChildren<SkinnedMeshRenderer>(true).ToDictionary(r=>r.name);
  var pathsAll=new HashSet<string>(root.GetComponentsInChildren<Transform>(true).Select(t=>AnimationUtility.CalculateTransformPath(t,root.transform)));
  foreach(var take in data.clips) {
   var src=AssetDatabase.LoadAllAssetsAtPath(folder+"/"+take.name+".fbx").OfType<AnimationClip>().FirstOrDefault(x=>!x.name.StartsWith("__preview__"));
   if (!src || src.humanMotion || Mathf.Abs(src.length-(take.last-take.first)/(float)data.fps)>.05f)throw new InvalidOperationException("Check Generic and take length "+take.name);
   var clip=UnityEngine.Object.Instantiate(src);clip.hideFlags=HideFlags.None;clip.name=take.name;clip.frameRate=data.fps;
   var unmapped=AnimationUtility.GetCurveBindings(src).Where(x=>x.type==typeof(Transform)&&!pathsAll.Contains(x.path)).Select(x=>x.path).Distinct().ToArray();
   if(unmapped.Length!=0)throw new InvalidOperationException("Mismatched hierarchy, keep matching Preserve Hierarchy. "+string.Join(", ",unmapped.Take(5)));
   if (take.first<1301)foreach(var v in data.tracks) {
    if(!paths.TryGetValue(v.renderer,out var r) || r.sharedMesh==null)throw new InvalidOperationException("Check renderer "+v.renderer);
    var mesh=r.sharedMesh;
    var names=Enumerable.Range(0,mesh.blendShapeCount).Select(mesh.GetBlendShapeName).Where(n=>n==v.key || n.EndsWith("."+v.key,StringComparison.Ordinal)).ToArray();
    if(names.Length!=1)throw new InvalidOperationException("Cannot resolve "+v.renderer+" "+v.key);
    var keys=new Keyframe[take.last-take.first+1];
    for(int i=0;i<keys.Length;i++) {
     int j=i+take.first-data.start;float w=v.percent[j];
     keys[i]=new Keyframe(i/(float)data.fps,w,(w-v.percent[Math.Max(0,j-1)])*data.fps,(v.percent[Math.Min(j+1,v.percent.Length-1)]-w)*data.fps);
    }
    var bind=EditorCurveBinding.FloatCurve(AnimationUtility.CalculateTransformPath(r.transform,root.transform),typeof(SkinnedMeshRenderer),"blendShape."+names[0]);
    AnimationUtility.SetEditorCurve(clip,bind,new AnimationCurve(keys));
   }
   AssetDatabase.CreateAsset(clip,AssetDatabase.GenerateUniqueAssetPath(folder+"/"+take.name+".anim"));
  }
  AssetDatabase.SaveAssets();
 }
}
}
#endif

