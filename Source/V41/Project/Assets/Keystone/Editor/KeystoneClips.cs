// Adapted locally from the V40 KeystoneClips.cs. Keep signed coefficients throughout.
using UnityEngine;
using UnityEditor;
using System;
using System.IO;
using System.Linq;
using System.Collections.Generic;

namespace Keystone41 {
 public static class KeystoneClips {
  public const string Base="Assets/Keystone/", Source=Base+"Source/", Output=Base+"Generated/";
  public static MorphSet Read(){
   var m=JsonUtility.FromJson<MorphSet>(File.ReadAllText(Source+"MorphCurves.json"));
   m.Validate();return m;
  }
  public static GameObject ImportRoot(string name){
   var obj=AssetDatabase.LoadAssetAtPath<GameObject>(Source+name+".fbx");
   if(!obj)throw new InvalidOperationException("Import failed "+name);
   return obj;
  }
  public static AnimationClip ReadClip(string name,int count){
   var a=AssetDatabase.LoadAllAssetsAtPath(Source+name+".fbx").OfType<AnimationClip>().Where(c=>!c.name.StartsWith("__preview__",StringComparison.Ordinal)).ToArray();
   if(a.Length!=1 || a[0].humanMotion || a[0].legacy)throw new InvalidOperationException(name+" needs one Generic clip");
   var clip=a[0];
   if(Mathf.Abs(clip.frameRate-24f)>.005f || Mathf.Abs(clip.length-(count-1)/24f)>.002f)throw new InvalidOperationException(name+" has invalid time base "+clip.frameRate+" "+clip.length);
   return clip;
  }
  public static T Put<T>(T asset,string path) where T:UnityEngine.Object {
   var old=AssetDatabase.LoadAssetAtPath<T>(path);
   if(old!=null){EditorUtility.CopySerialized(asset,old);EditorUtility.SetDirty(old);UnityEngine.Object.DestroyImmediate(asset);return old;}
   AssetDatabase.CreateAsset(asset,path);return asset;
  }
  public static AnimationCurve Linear(float[] values) {
   var keys=new Keyframe[values.Length];
   for(int i=0;i<values.Length;i++){
    float v=values[i];
    keys[i]=new Keyframe(i/24f,v,24f*(v-values[Math.Max(0,i-1)]),24f*(values[Math.Min(i+1,values.Length-1)]-v));
   }
   return new AnimationCurve(keys);
  }
  public static Dictionary<string,SkinnedMeshRenderer> Skins(GameObject target) {
   return target.GetComponentsInChildren<SkinnedMeshRenderer>(true).ToDictionary(o=>o.name);
  }
  public static int Morph(Mesh m,string k) {
   int id=-1;
   for(int j=0;j<m.blendShapeCount;j++)if(Names.Match(m.GetBlendShapeName(j),k)){
    if(id!=-1)throw new InvalidOperationException("Ambiguous "+k);id=j;
   }
   if(id==-1)throw new InvalidOperationException("Missing "+m.name+" / "+k);
   return id;
  }
  public static AnimationClip Build(GameObject target,TakeSpec take,MorphSet data){
   var src=ReadClip(take.name,take.Count);
   var paths=target.GetComponentsInChildren<Transform>(true).Select(t=>AnimationUtility.CalculateTransformPath(t,target.transform)).ToArray();
   var bones=new HashSet<string>();var tracks=new List<EditorCurveBinding>();var curves=new List<AnimationCurve>();
   // Copy every local translation. Generic animator motion channels require a fresh import with root extraction disabled.
   foreach(var b in AnimationUtility.GetCurveBindings(src)){
    if(b.type==typeof(SkinnedMeshRenderer))throw new InvalidOperationException("Unexpected baked mesh channel in skeleton-only take");
    var dst=b;
    if(b.type==typeof(Transform)){
     dst.path=Names.Resolve(paths,b.path);bones.Add(dst.path);
    } else if(b.type==typeof(Animator) && (b.propertyName.StartsWith("RootT")||b.propertyName.StartsWith("MotionT"))){
     var value=AnimationUtility.GetEditorCurve(src,b);
     if(value.keys.Any(k=>Mathf.Abs(k.value)>.0001f))throw new InvalidOperationException(take.name+" extracted root. Set Motion Node to None for Generic and reimport.");
    }
    tracks.Add(dst);curves.Add(AnimationUtility.GetEditorCurve(src,b));
   }
   if(bones.Count<150)Debug.LogWarning(take.name+" retained "+bones.Count+" animated paths. Inspect constant tracks and BakeMesh comparison.");
   if(!bones.Any(b=>b=="Root"||b.EndsWith("/Root",StringComparison.Ordinal)))throw new InvalidDataException("Missing Root "+take.name);
   var renderers=Skins(target);
   if(!take.Independent)foreach(var row in data.tracks){
    if(!renderers.TryGetValue(row.renderer,out var sk))throw new InvalidOperationException("Unresolved renderer "+row.renderer);
    int id=Morph(sk.sharedMesh,row.key);
    string path=AnimationUtility.CalculateTransformPath(sk.transform,target.transform);
    tracks.Add(EditorCurveBinding.FloatCurve(path,typeof(SkinnedMeshRenderer),"blendShape."+sk.sharedMesh.GetBlendShapeName(id)));
    curves.Add(Linear(data.Slice(take,row)));
   }
   var clip=new AnimationClip{name=take.name,frameRate=24f};
   AnimationUtility.SetEditorCurves(clip,tracks.ToArray(),curves.ToArray());
   if(Mathf.Abs(clip.length-take.Length)>.002f)throw new InvalidOperationException("Duration mismatch "+take.name);
   return Put(clip,Output+take.name+".anim");
  }
 }
 // Scoped only to the research package. No changes to unrelated imported assets.
 public sealed class KeystoneModelSettings:AssetPostprocessor {
  public override uint GetVersion(){return 41;}
  void OnPreprocessModel(){
   if(!assetPath.StartsWith(KeystoneClips.Source,StringComparison.Ordinal)||!assetPath.EndsWith(".fbx",StringComparison.OrdinalIgnoreCase))return;
   var m=(ModelImporter)assetImporter;
   m.globalScale=1;m.useFileScale=true;m.bakeAxisConversion=false;
   m.preserveHierarchy=true;m.optimizeGameObjects=false;m.weldVertices=false;
   m.isReadable=true;m.importBlendShapes=true;
   m.importNormals=ModelImporterNormals.Import;
   m.importBlendShapeNormals=ModelImporterNormals.Import;
   m.importTangents=ModelImporterTangents.CalculateMikk;
   m.optimizeMeshPolygons=false;m.optimizeMeshVertices=false;m.meshCompression=ModelImporterMeshCompression.Off;
   m.skinWeights=ModelImporterSkinWeights.Custom;m.maxBonesPerVertex=4;m.minBoneWeight=0f;
   m.importAnimation=true;m.animationType=ModelImporterAnimationType.Generic;
   m.avatarSetup=ModelImporterAvatarSetup.CreateFromThisModel;
   m.motionNodeName="";m.animationCompression=ModelImporterAnimationCompression.Off;m.resampleCurves=false;
   m.materialImportMode=ModelImporterMaterialImportMode.ImportStandard;
   m.materialName=ModelImporterMaterialName.BasedOnMaterialName;
   m.materialLocation=ModelImporterMaterialLocation.InPrefab;
   m.importCameras=false;m.importLights=false;
  }
 }
}
