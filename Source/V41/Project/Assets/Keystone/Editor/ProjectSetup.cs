using System;
using System.IO;
using System.Linq;
using System.Collections.Generic;
using UnityEngine;
using UnityEditor;
using UnityEngine.Rendering;
using UnityEngine.Rendering.Universal;
using Object=UnityEngine.Object;

namespace Keystone41 {
 public static class ProjectSetup {
  public const string Stage="Assets/Keystone/Stage/Showroom.unity";
  public const string Generated=KeystoneClips.Output;
  public const string Prefabs=Generated+"Resources/Keystone41/";
  public static readonly string Report=Path.GetFullPath("K41_Results");
  [InitializeOnLoadMethod] static void ProjectOpened(){
   if(Application.isBatchMode || PlayerSettings.productName!="Keystone V41" || !File.Exists("ProjectSettings/Keystone41.autobuild"))return;
   EditorApplication.delayCall+=WaitReady;
  }
  static void WaitReady(){
   if(EditorApplication.isCompiling || EditorApplication.isUpdating){EditorApplication.delayCall+=WaitReady;return;}
   if(File.Exists(Prefabs+"Actor.prefab") && File.Exists(Generated+"Ready.txt") && File.ReadAllText(Generated+"Ready.txt").StartsWith("Built in Unity"))return;
   if(SessionState.GetBool("K41.Setup",false))return;
   SessionState.SetBool("K41.Setup",true);
   try{Build();}catch(Exception ex){Debug.LogError("V41 setup did not finish. Fix Console errors and run Tools > Keystone 41 > 1 Build. "+ex);}
  }
  static void ConfigurePipeline(){
   PlayerSettings.colorSpace=ColorSpace.Linear;
   PlayerSettings.enableFrameTimingStats=true;PlayerSettings.legacyClampBlendShapeWeights=false;
   PlayerSettings.defaultScreenWidth=1920;PlayerSettings.defaultScreenHeight=1080;
   QualitySettings.vSyncCount=0;QualitySettings.skinWeights=SkinWeights.FourBones;
   var data=AssetDatabase.LoadAssetAtPath<UniversalRendererData>(Generated+"Forward.asset");
   if(!data){
    data=ScriptableObject.CreateInstance<UniversalRendererData>();
    data.name="Forward";data.renderingMode=UnityEngine.Rendering.Universal.RenderingMode.Forward;
    AssetDatabase.CreateAsset(data,Generated+"Forward.asset");
   }
   var asset=AssetDatabase.LoadAssetAtPath<UniversalRenderPipelineAsset>(Generated+"KeystoneURP.asset");
   if(!asset){
    asset=UniversalRenderPipelineAsset.Create(data);
    AssetDatabase.CreateAsset(asset,Generated+"KeystoneURP.asset");
   }
   asset.renderScale=1f;asset.msaaSampleCount=1;asset.supportsHDR=false;asset.useSRPBatcher=true;
   GraphicsSettings.defaultRenderPipeline=asset;
   int prior=QualitySettings.GetQualityLevel();
   for(int i=0;i<QualitySettings.names.Length;i++){
    QualitySettings.SetQualityLevel(i,false);QualitySettings.renderPipeline=asset;
    QualitySettings.vSyncCount=0;QualitySettings.skinWeights=SkinWeights.FourBones;
   }
   QualitySettings.SetQualityLevel(prior,true);
   EditorUtility.SetDirty(data);EditorUtility.SetDirty(asset);
   EditorBuildSettings.scenes=new[]{new EditorBuildSettingsScene(Stage,true)};
  }
  public static GameObject Spawn(string name){
   var go=Object.Instantiate(KeystoneClips.ImportRoot(name));
   go.name=name;
   foreach(var a in go.GetComponentsInChildren<Animator>(true)){a.enabled=false;a.applyRootMotion=false;}
   return go;
  }
  public static Transform Bone(GameObject go,string k){
   return go.GetComponentsInChildren<Transform>(true).Single(b=>b.name==k);
  }
  public static void Prepare(){
   Directory.CreateDirectory(Report);Directory.CreateDirectory(Prefabs);AssetDatabase.Refresh();
   ConfigurePipeline();
  }
  static void Import(string path){
   var m=AssetImporter.GetAtPath(KeystoneClips.Source+path+".fbx")as ModelImporter;
   if(m==null)throw new FileNotFoundException(path);
   m.SaveAndReimport();
  }
  public static void Guard(GameObject model,bool moving){
   var root=Bone(model,"Root");
   var skins=KeystoneClips.Skins(model);
   var transforms=model.GetComponentsInChildren<Transform>(true);
   var rows=File.ReadAllLines(KeystoneClips.Source+"Skeleton.csv").Skip(1).Where(x=>x.Length>0).Select(x=>x.Split(',')).ToArray();
   var report=new List<string>{"model="+model.name,"Root="+AnimationUtility.CalculateTransformPath(root,model.transform),"colorSpace="+QualitySettings.activeColorSpace};
   var defects=new List<string>();
   if(rows.Length!=156||root.parent==null||root.parent.name!="Keystone")defects.Add("Root or Keystone container mismatch");
   foreach(var row in rows){
    var ids=transforms.Where(b=>b.name==row[0]).ToArray();
    if(ids.Length!=1||(row[1].Length>0&&(ids[0].parent==null||ids[0].parent.name!=row[1])))defects.Add("Hierarchy "+row[0]);
   }
   var expected=File.ReadAllLines(KeystoneClips.Base+"Config/ExpectedAttributes.csv").Skip(1).Select(line=>line.Split(',')).ToDictionary(z=>z[0]);
   int total=0,fit=0,vertices=0;
   foreach(var r in skins.Values){
    Mesh m=r.sharedMesh;vertices+=m.vertexCount;total+=m.blendShapeCount;
    for(int j=0;j<m.blendShapeCount;j++)if(Names.Short(m.GetBlendShapeName(j)).StartsWith("Fit_",StringComparison.Ordinal))fit++;
    if(m.bindposes.Length!=r.bones.Length||r.bones.Any(t=>!t))defects.Add("Missing bind or bone "+r.name);
    if(!m.isReadable||m.normals.Length!=m.vertexCount)defects.Add("Unreadable mesh or missing normals "+r.name);
    if(m.boneWeights.Any(w=>Mathf.Abs(w.weight0+w.weight1+w.weight2+w.weight3-1f)>.001f))defects.Add("Weight sum "+r.name);
    var attr=expected[r.name];
    if(int.Parse(attr[1])>0&&m.uv.Length!=m.vertexCount)defects.Add("Missing UV0 on "+r.name);
    if(int.Parse(attr[1])>1&&m.uv2.Length!=m.vertexCount)defects.Add("Missing second UV on "+r.name);
    if(int.Parse(attr[2])>0&&m.colors32.Length!=m.vertexCount)defects.Add("Missing color on "+r.name);
    if(int.Parse(attr[2])>1)report.Add("Additional constant white color stream in FBX, verify manually: "+r.name);
    int zero=m.normals.Count(n=>n.sqrMagnitude<1e-10f);
    if(zero>0)report.Add("Zero-length normals: "+r.name+" "+zero);
    report.Add(r.name+" uv2="+m.uv2.Length+" V="+m.vertexCount+" UV="+m.uv.Length+" colors="+m.colors32.Length+" bind="+m.bindposes.Length+" shapes="+m.blendShapeCount);
   }
   if(total!=404||fit!=366||skins.Count!=131)defects.Add("Imported skin or shape count differs");
   report.Add("Meshes="+skins.Count+" Bones="+rows.Length+" Vertices="+vertices+" BlendShapes="+total+" SignedFit="+fit);
   report.AddRange(defects);File.WriteAllLines(Path.Combine(Report,moving?"FullStructure.txt":"BindStructure.txt"),report);
   if(defects.Count>0)throw new InvalidDataException(string.Join(" / ",defects.Take(6)));
  }
  static void Save(string modelName,string output,Motion[] takes){
   var parent=new GameObject(output);
   try{
    GameObject obj=Spawn(modelName);obj.transform.SetParent(parent.transform,false);
    LookBuilder.Bind(obj);
    var a=parent.AddComponent<KeystoneActor>();a.subject=obj;a.motions=takes;
    a.pelvis=Bone(obj,"DEF-Spine");a.head=Bone(obj,"DEF-Head");a.rootMotion=Bone(obj,"Root");a.materials=obj.GetComponent<LookSwitch>();
    foreach(var r in obj.GetComponentsInChildren<SkinnedMeshRenderer>(true)){r.quality=SkinQuality.Bone4;r.updateWhenOffscreen=true;}
    if(PrefabUtility.SaveAsPrefabAsset(parent,Prefabs+output+".prefab")==null)throw new IOException(output);
   } finally{Object.DestroyImmediate(parent);}
  }
  [MenuItem("Tools/Keystone 41/1 Build")]
  public static void Build(){
   Prepare();
   string sentinel=Generated+"Ready.txt";
   if(File.Exists(sentinel))File.WriteAllText(sentinel,"Building");
   Import("Full");var full=KeystoneClips.ReadClip("Full",576);
   var a=Spawn("Full");try{Guard(a,true);}finally{Object.DestroyImmediate(a);}
   LookBuilder.Build();
   var fullTake=new Motion{title="Full   /   701 - 1276",first=701,last=1276,clip=full};
   Save("Full","FullImport",new[]{fullTake});
   Import("Keystone");var k=Spawn("Keystone");
   try{
    Guard(k,false);var data=KeystoneClips.Read();
    // Full is sampled against Keystone only if the avatar paths are identical.
    var paths=new HashSet<string>(k.GetComponentsInChildren<Transform>(true).Select(t=>AnimationUtility.CalculateTransformPath(t,k.transform)));
    foreach(var b in AnimationUtility.GetCurveBindings(full))if(!paths.Contains(b.path))throw new InvalidDataException("Unbound Full path "+b.path);
    var takes=new List<Motion>{fullTake,new Motion{title="Bind   /   A pose",first=1,last=1}};
    foreach(var take in data.clips){
     Import(take.name);
     var clip=KeystoneClips.Build(k,take,data);takes.Add(new Motion{title=take.name,clip=clip,first=take.first,last=take.last});
    }
    Save("Keystone","Actor",takes.ToArray());
   }finally{Object.DestroyImmediate(k);}
   AssetDatabase.SaveAssets();
   var urp=UnityEditor.PackageManager.PackageInfo.FindForAssembly(typeof(UniversalRenderPipelineAsset).Assembly);
   string summary="Built in Unity "+Application.unityVersion+" URP "+urp?.version+"\n"+SystemInfo.graphicsDeviceName+"\n"+QualitySettings.activeColorSpace+"\nPending: run Audit and Player benchmarks.";
   File.WriteAllText(sentinel,summary);File.WriteAllText(Path.Combine(Report,"Build.txt"),summary);AssetDatabase.Refresh();
   Debug.Log("V41 generated. Open "+Stage+" and run Tools > Keystone 41 > 2 Verify.");
  }
  [MenuItem("Tools/Keystone 41/2 Verify")]
  public static void Verify(){
   Directory.CreateDirectory(Report);var full=KeystoneClips.ReadClip("Full",576);
   var first=Spawn("Full");
   try{Guard(first,true);MeshAudit.Run(first,full,Report);}finally{Object.DestroyImmediate(first);}
   var k=Spawn("Keystone");
   try{Guard(k,false);MeshAudit.RunBind(k,Report);}finally{Object.DestroyImmediate(k);}
   k=Spawn("Keystone");
   try{MeshAudit.RunHold(k,AssetDatabase.LoadAssetAtPath<AnimationClip>(Generated+"HoldShuffle.anim"),Report);}finally{Object.DestroyImmediate(k);}
   SegmentAudit.Execute(Report);
   foreach(string prefix in new[]{"","Bind","Hold"}){
    string report=File.ReadAllText(Path.Combine(Report,prefix+"MeshAudit.json"));
    if(!report.Contains("\"PASS\""))throw new InvalidDataException("Inspect "+prefix+"MeshAudit.json");
   }
  }
  [MenuItem("Tools/Keystone 41/3 Build Windows player")]
  public static void Player(){
   if(!File.Exists(Generated+"Ready.txt")||!File.ReadAllText(Generated+"Ready.txt").StartsWith("Built in Unity"))throw new InvalidOperationException("Run Build first");
   string folder=Path.GetFullPath("K41_Player");Directory.CreateDirectory(folder);
   var opts=new BuildPlayerOptions {scenes=new[]{Stage},locationPathName=Path.Combine(folder,"Keystone41.exe"),target=BuildTarget.StandaloneWindows64,options=BuildOptions.None};
   var report=BuildPipeline.BuildPlayer(opts);
   if(report.summary.result!=UnityEditor.Build.Reporting.BuildResult.Succeeded)throw new InvalidOperationException("Windows player build failed");
  }
  public static void Batch(){Build();Verify();}
 }
}
