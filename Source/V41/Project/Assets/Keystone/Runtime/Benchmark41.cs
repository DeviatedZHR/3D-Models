using System;
using System.Collections;
using System.Collections.Generic;
using System.Globalization;
using System.IO;
using System.Linq;
using Unity.Profiling;
using Unity.Profiling.LowLevel.Unsafe;
using UnityEngine;

namespace Keystone41 {
 [RequireComponent(typeof(Showroom))]
 public sealed class Benchmark41:MonoBehaviour {
  public bool active { get; private set; }
  public int warmup=120, count=480;
  readonly List<ProfilerRecorder> rec=new List<ProfilerRecorder>();
  readonly List<string> names=new List<string>();
  readonly FrameTiming[] t=new FrameTiming[1];
  Showroom view;
  static readonly CultureInfo inv=CultureInfo.InvariantCulture;
  void Start(){if(Environment.GetCommandLineArgs().Contains("-keystoneBenchmark"))Begin();}
  void Register(){
   var all=new List<ProfilerRecorderHandle>();ProfilerRecorderHandle.GetAvailable(all);
   var exact=new HashSet<string>{"Main Thread","Render Thread","GPU Frame Time","Draw Calls Count","SetPass Calls Count","Batches Count","Triangles Count","Total Used Memory","GC Used Memory","Gfx Used Memory","System Used Memory"};
   foreach(var handle in all){
    var d=ProfilerRecorderHandle.GetDescription(handle);
    string id=d.Name,name=id.Replace(" ","").ToLowerInvariant();
    if(!exact.Contains(id)&&!name.Contains("blendshape")&&!name.Contains("skinmesh")&&!name.Contains("skinning")&&!name.Contains("skinnedmesh"))continue;
    try{
     var r=ProfilerRecorder.StartNew(d.Category,id,1,ProfilerRecorderOptions.SumAllSamplesInFrame|ProfilerRecorderOptions.WrapAroundWhenCapacityReached|ProfilerRecorderOptions.StartImmediately);
     if(!r.Valid){r.Dispose();continue;}
     rec.Add(r);names.Add((id+" ["+d.UnitType+"]").Replace(',','_'));
    }catch(Exception e){Debug.LogWarning(id+": "+e.Message);}
   }
  }
  void Release(){foreach(var r in rec)r.Dispose();rec.Clear();names.Clear();}
  void OnDisable(){StopAllCoroutines();Release();active=false;}
  public void Begin(){
   if(active)return;
   view=GetComponent<Showroom>();
   if(!view || !view.actor || !view.actor.Ready)return;
   if(!Application.isEditor)Screen.SetResolution(1920,1080,FullScreenMode.Windowed);
   active=true;StartCoroutine(Run());
  }
  static string N(double n)=>n>0?n.ToString("0.######",inv):"";
  IEnumerator Run(){
   for(int i=0;i<12;i++)yield return null;
   if(Screen.width!=1920||Screen.height!=1080){Debug.LogError("Benchmark cancelled. Select a 1920x1080 Game view / player.");active=false;yield break;}
   string folder=Path.Combine(Application.persistentDataPath,"Keystone41",DateTime.UtcNow.ToString("yyyyMMdd-HHmmss"));Directory.CreateDirectory(folder);
   var actor=view.actor;bool panel=view.showUI;
   var restoreIndex=actor.index;int cursor=actor.Frame-actor.Current.first,initialView=view.framing;
   bool playing=actor.playing,style=actor.materials.Stylized;float speed=actor.speed;
   var lines=new List<string>(count*3+4);var stats=new List<string>{"view,frames,seconds,averageFPS,p95_ms,p99_ms,fraction_under_16_667_ms"};
   try{
    view.showUI=false;actor.materials.SetStyle(true);actor.speed=1;actor.playing=true;
    Register();File.WriteAllText(Path.Combine(folder,"machine.txt"),Application.unityVersion+"\nEditor="+Application.isEditor+"\n"+SystemInfo.processorType+"\n"+SystemInfo.graphicsDeviceName+"\n"+SystemInfo.graphicsDeviceVersion+"\n1920x1080, Full / Toon / LOD0, 24fps source. Empty fields = no sample. Profiler columns are raw units and may overlap. FrameTiming is delayed; do not pair GPU times with source frame IDs.\n");
    lines.Add("view,index,sourceFrame,frame_ms,FrameTiming_cpu_ms,FrameTiming_gpu_ms"+(names.Count==0?"":","+string.Join(",",names)));
    var end=new WaitForEndOfFrame();
    for(int p=0;p<3;p++){
     string stage=new[]{"body","bust","face"}[p];view.SetView(p);actor.Select(0);
     for(int j=0;j<warmup;j++)yield return end;
     actor.Select(0);
     double start=Time.realtimeSinceStartupAsDouble,prev=start;var samples=new List<double>();
     for(int i=0;i<count;i++){
      FrameTimingManager.CaptureFrameTimings();yield return end;
      if(Screen.width!=1920||Screen.height!=1080||!Application.isFocused)throw new InvalidOperationException("Game view lost focus or resolution");
      double now=Time.realtimeSinceStartupAsDouble,dt=(now-prev)*1000;prev=now;samples.Add(dt);
      uint got=FrameTimingManager.GetLatestTimings(1,t);
      string row=stage+","+i+","+actor.Frame+","+N(dt)+","+(got>0?N(t[0].cpuFrameTime):"")+","+(got>0?N(t[0].gpuFrameTime):"");
      foreach(var r in rec)row+=","+(r.Valid&&r.Count>0?r.LastValue.ToString(inv):"");
      lines.Add(row);
     }
     double elapsed=prev-start;samples.Sort();
     stats.Add(stage+","+count+","+N(elapsed)+","+N(count/elapsed)+","+N(samples[(int)(.95*(count-1))])+","+N(samples[(int)(.99*(count-1))])+","+((double)samples.Count(v=>v<=1000.0/60)/count).ToString(inv));
    }
    File.WriteAllLines(Path.Combine(folder,"raw.csv"),lines);File.WriteAllLines(Path.Combine(folder,"summary.csv"),stats);
    Debug.Log("Benchmark saved: "+folder);
   } finally{
    Release();actor.Select(restoreIndex);actor.Seek(cursor);actor.playing=playing;actor.speed=speed;actor.materials.SetStyle(style);
    view.showUI=panel;view.SetView(initialView);active=false;
   }
  }
 }
}
