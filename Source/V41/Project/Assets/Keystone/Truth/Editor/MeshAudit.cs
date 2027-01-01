// CPU skinning diagnostics for Unity 6. Call in the Editor after import, on isolated FBX instances.
// The Blender reference is independent of the FBX importer. The binary stays under Editor.
#if UNITY_EDITOR
using System;
using System.Collections.Generic;
using System.IO;
using System.IO.Compression;
using System.Linq;
using System.Text;
using System.Globalization;
using System.Security.Cryptography;
using UnityEngine;

namespace Keystone41
{
    public static class MeshAudit
    {
        public static void Run(GameObject model, AnimationClip fullClip, string outputDirectory)
            => Check(model, fullClip, outputDirectory, "",701,1276,701,576);
        public static void RunBind(GameObject model,string outputDirectory)
            => Check(model,null,outputDirectory,"Bind",1,1,1,1);
        public static void RunHold(GameObject model,AnimationClip holdShuffleClip,string outputDirectory)
            => Check(model,holdShuffleClip,outputDirectory,"Hold",1344,1344,1301,97);

        const string FileName="Assets/Keystone/Truth/Editor/V40Truth.bytes";
        const string FileDigest="d2673568c13801cf2d8ee50d540dcefb76aa44aaacca4c1b130c5fa203db80cf";
        const float Cell=.000020f; // 20 micrometres
        static readonly CultureInfo Inv=CultureInfo.InvariantCulture;
        static StreamWriter Writer(string file) => new StreamWriter(file,false,new UTF8Encoding(true));
        static string S(BinaryReader b) => Encoding.UTF8.GetString(b.ReadBytes(b.ReadInt32()));
        static Vector3 V(BinaryReader b) => new Vector3(b.ReadSingle(),b.ReadSingle(),b.ReadSingle());
        static string Num(double value) => value.ToString("0.########",Inv);
        static Vector3 ConvertAxes(Vector3 v,int i)
        {
            // Only apply one fixed signed permutation. Never use per-frame translations or fitted scaling.
            switch(i){
                case 0: return new Vector3(-v.x,v.z,-v.y);
                case 1: return new Vector3(v.x,v.z,v.y);
                case 2: return new Vector3(v.y,v.z,-v.x);
                case 3: return new Vector3(-v.y,v.z,v.x);
                case 4: return new Vector3(v.x,v.z,-v.y);
                case 5: return new Vector3(-v.x,v.z,v.y);
                case 6: return new Vector3(-v.y,v.z,-v.x);
                default: return new Vector3(v.y,v.z,v.x);
            }
        }
        static readonly string[] Axes={"-X Z -Y","X Z Y","Y Z -X","-Y Z X","X Z -Y","-X Z Y","-Y Z -X","Y Z X"};
        [Serializable] sealed class Results {
            public string status="NOT_COMPLETE",basis,clip,referenceSha256=FileDigest;
            public int first,last,frames,referenceBones,foundBones,parentErrors,renderers,parts,shapeCount,fitCount,missingShapes,maxInfluences,invalidWeights;
            public int sampled,covered,splitSamples,ambiguousLinks,bindMissing,unmatchedUnityVertices,partsWithColors,partsWithNormals,partsWithUV,uvMismatch;
            public int badFrames,missingNegative,negativeChecks,negativeErrors,coefficientErrors,wrongRootFrames;
            public double maxBindBoneMM,maxReferenceRestMM,peakWeightDelta,peakUVDistance,maxPoseBoneMM,rootDeltaPeakMM,rootXZMetres,walkXZMetres;
            public double peakVertexMM,vertexRMSmm,p95UpperMM,maxShapePctError,clipSeconds,clipFps;
            public string convention="Unity world. No pose centering. Raw root is measured once. Sparse positional quantization <0.053 mm. Vertex thresholds RMS 0.25 mm / peak 1 mm; root peak 0.5 mm; bone 1 mm; shape 0.05 percentage points.";
            public List<string> findings=new List<string>();
        }
        struct BoneW { public int index; public float w; }
        sealed class SourcePoint {
            public Vector3 xyz;
            public Vector2[] uv;
            public BoneW[] bones;
            public List<int> targets=new List<int>(1);
        }
        sealed class Stats {
            public double ss,peak;
            public long n;
            public int worstFrame=-1,worstVertex=-1;
            public double Rms => n==0 ? -1 : Math.Sqrt(ss/n);
            public void Add(double v,int f,int i){
                ss+=v*v; n++;
                if(v>peak){peak=v;worstFrame=f;worstVertex=i;}
            }
        }
        sealed class Piece {
            public string name;
            public int[] sample,keyIndices;
            public string[] shapeNames;
            public SourcePoint[] points;
            public SkinnedMeshRenderer skin;
            public Mesh baked;
            public int matched,unexpected,ambiguous,split,uvMismatch,weightError;
            public double maxUv,maxW,restMM;
            public Stats stats=new Stats();
            public readonly List<Vector3> buffer=new List<Vector3>();
        }
        static Piece ReadPart(BinaryReader br,int basis)
        {
            var m=new Piece{name=S(br)};
            m.points=new SourcePoint[br.ReadInt32()];m.sample=new int[br.ReadInt32()];
            for(int i=0;i<m.sample.Length;i++)m.sample[i]=br.ReadInt32();
            for(int i=0;i<m.points.Length;i++)m.points[i]=new SourcePoint{xyz=ConvertAxes(V(br),basis)};
            foreach(var v in m.points){
                v.uv=new Vector2[br.ReadInt32()];
                for(int i=0;i<v.uv.Length;i++)v.uv[i]=new Vector2(br.ReadSingle(),br.ReadSingle());
                v.bones=new BoneW[br.ReadInt32()];
                for(int i=0;i<v.bones.Length;i++)v.bones[i]=new BoneW{index=br.ReadInt32(),w=br.ReadSingle()};
            }
            m.shapeNames=new string[br.ReadInt32()];m.keyIndices=new int[m.shapeNames.Length];
            for(int i=0;i<m.shapeNames.Length;i++){m.shapeNames[i]=S(br);m.keyIndices[i]=-1;}
            return m;
        }
        static float WeightDelta(BoneW[] a,BoneW[] b)
        {
            float worst=0;
            foreach(var v in a){float d=v.w;foreach(var u in b)if(u.index==v.index)d-=u.w;worst=Math.Max(worst,Math.Abs(d));}
            foreach(var u in b){bool found=false;foreach(var v in a)if(v.index==u.index)found=true;if(!found)worst=Math.Max(worst,u.w);}
            return worst;
        }
        static Vector3Int Bin(Vector3 v)=>Vector3Int.FloorToInt(v/Cell);
        static void Map(Piece m,Transform[] bones,Results summary)
        {
            var mesh=m.skin.sharedMesh;
            if(!mesh||!mesh.isReadable)throw new InvalidOperationException("Read/Write is required on "+m.name);
            m.baked=new Mesh{name="Truth temporary "+m.name};
            var table=new Dictionary<Vector3Int,List<int>>();
            for(int i=0;i<m.points.Length;i++){
                var key=Bin(m.points[i].xyz);List<int> ids;
                if(!table.TryGetValue(key,out ids))table.Add(key,ids=new List<int>());
                ids.Add(i);
            }
            for(int j=0;j<mesh.blendShapeCount;j++){
                string key=mesh.GetBlendShapeName(j);
                int k=Array.FindIndex(m.shapeNames,v=>v==key||key.EndsWith("."+v,StringComparison.Ordinal));
                if(k>=0&&m.keyIndices[k]<0)m.keyIndices[k]=j;
                else summary.findings.Add("Unexpected or repeated channel "+m.name+" "+key);
                if(key.StartsWith("Fit_",StringComparison.Ordinal)||key.Contains(".Fit_"))summary.fitCount++;
            }
            summary.shapeCount+=mesh.blendShapeCount;
            for(int k=0;k<m.keyIndices.Length;k++)if(m.keyIndices[k]<0){
                summary.missingShapes++;if(summary.missingShapes<9)summary.findings.Add("Missing "+m.name+"."+m.shapeNames[k]);
            }
            var skBones=m.skin.bones;var look=skBones.Select(b=>Array.IndexOf(bones,b)).ToArray();
            var nums=mesh.GetBonesPerVertex(); var all=mesh.GetAllBoneWeights();
            var original=mesh.vertices;var uv=mesh.uv;
            if(uv.Length>0)summary.partsWithUV++;
            if(mesh.HasVertexAttribute(UnityEngine.Rendering.VertexAttribute.Normal))summary.partsWithNormals++;
            if(mesh.HasVertexAttribute(UnityEngine.Rendering.VertexAttribute.Color))summary.partsWithColors++;
            // Bidirectional rest correspondence. Near-coincident points can round onto the same FBX coordinate.
            var reverse=new int[m.points.Length];var nearest=new float[m.points.Length];
            for(int k=0;k<reverse.Length;k++){reverse[k]=-1;nearest[k]=float.MaxValue;}
            int weightAt=0;var match=new List<int>();
            for(int j=0;j<original.Length;j++){
                int n=nums.Length>0?nums[j]:0;
                summary.maxInfluences=Math.Max(n,summary.maxInfluences);
                var w=new BoneW[n];float sum=0;
                for(int k=0;k<n;k++){
                    BoneWeight1 e=all[weightAt++];
                    int idx=e.boneIndex>=0&&e.boneIndex<look.Length ? look[e.boneIndex] : -1;
                    w[k]=new BoneW{index=idx,w=e.weight};sum+=e.weight;
                    if(idx<0||e.weight<0)summary.invalidWeights++;
                }
                if(n==0||n>4||Math.Abs(sum-1)>.0003f)summary.invalidWeights++;
                Vector3 x=m.skin.transform.TransformPoint(original[j]);var bin=Bin(x);
                float best=float.MaxValue,err=0,dw=0,du=0;match.Clear();
                for(int a=-1;a<=1;a++)for(int b=-1;b<=1;b++)for(int c=-1;c<=1;c++){
                    List<int> ids;if(!table.TryGetValue(bin+new Vector3Int(a,b,c),out ids))continue;
                    foreach(var i in ids){
                        var v=m.points[i];float distance=(x-v.xyz).magnitude;
                        if(distance>Cell)continue;
                        float delta=WeightDelta(v.bones,w),uvErr=v.uv.Length>0?1e4f:0;
                        if(uv.Length==original.Length)foreach(var u in v.uv)uvErr=Math.Min(uvErr,(uv[j]-u).magnitude);
                        float score=distance+Math.Min(.001f,delta)*.002f+Math.Min(.001f,uvErr)*.002f;
                        if(distance<=.000002f&&delta<=.0003f&&uvErr<=.0001f&&score<nearest[i]){nearest[i]=score;reverse[i]=j;}
                        if(score<best-1e-8f){match.Clear();best=score;err=distance;dw=delta;du=uvErr;}
                        if(Math.Abs(score-best)<=1e-8f)match.Add(i);
                    }
                }
                if(match.Count==0){m.unexpected++;continue;}
                if(match.Count>1)m.ambiguous++;
                // Coincident vertices are deliberately compared to EVERY tied candidate. No best-pose search.
                foreach(int i in match)m.points[i].targets.Add(j);
                m.restMM=Math.Max(m.restMM,err*1000d);m.maxW=Math.Max(m.maxW,dw);m.maxUv=Math.Max(m.maxUv,du);
                if(dw>.0003f)m.weightError++;if(du>.0001f)m.uvMismatch++;
            }
            // A tiny coordinate tie is checked against both points, never compensated by motion.
            for(int k=0;k<m.points.Length;k++)if(m.points[k].targets.Count==0&&reverse[k]>=0){
                m.points[k].targets.Add(reverse[k]);m.ambiguous++;
                m.restMM=Math.Max(m.restMM,1000*(m.points[k].xyz-m.skin.transform.TransformPoint(original[reverse[k]])).magnitude);
            }
            m.matched=m.points.Count(v=>v.targets.Count!=0);m.split=m.points.Count(v=>v.targets.Count>1);
            summary.maxReferenceRestMM=Math.Max(summary.maxReferenceRestMM,m.restMM);
            summary.peakWeightDelta=Math.Max(summary.peakWeightDelta,m.maxW);
            summary.peakUVDistance=Math.Max(summary.peakUVDistance,m.maxUv);
            summary.uvMismatch+=m.uvMismatch;summary.bindMissing+=m.points.Length-m.matched;
            summary.unmatchedUnityVertices+=m.unexpected;summary.ambiguousLinks+=m.ambiguous;
        }
        static bool Critical(int f,string key)
            => f==736&&key=="Fit_0938_01" || f==758&&key=="Fit_0538_01" ||
               f==1057&&key=="Fit_0946_00" || f==1058&&key=="Fit_0538_00";
        static string Format(params object[] items)=>string.Join(",",items.Select(x=>System.Convert.ToString(x,Inv)));
        static void Check(GameObject model,AnimationClip clip,string folder,string prefix,int first,int last,int zero,int count)
        {
            Directory.CreateDirectory(folder);
            var summary=new Results{first=first,last=last,clip=clip?clip.name:"Bind"};
            var pieces=new List<Piece>();
            string outName=Path.Combine(folder,prefix+"Mesh");
            var world=new Stats();var histogram=new int[10002];
            try{
                if(!model||(!clip&&first!=1))throw new ArgumentException("A live untouched FBX instance and the exact clip are required.");
                if(clip){
                    summary.clipFps=clip.frameRate;summary.clipSeconds=clip.length;
                    if(Math.Abs(clip.frameRate-24)>.001||Math.Abs(clip.length-(count-1)/24f)>.001||clip.humanMotion)
                        summary.findings.Add("Expected Generic at 24 fps and exact duration "+Num((count-1)/24d)+" s.");
                    if(clip.isLooping)summary.findings.Add("Loop Time is on. Endpoints may wrap.");
                }
                string source=Path.Combine(Directory.GetParent(Application.dataPath).FullName,FileName);
                using(var stream=File.OpenRead(source))using(var alg=SHA256.Create()){
                    if(BitConverter.ToString(alg.ComputeHash(stream)).Replace("-","").ToLowerInvariant()!=FileDigest)
                        throw new InvalidDataException("Reference checksum mismatch.");
                }
                using(var fs=File.OpenRead(source))using(var gz=new GZipStream(fs,CompressionMode.Decompress))
                using(var br=new BinaryReader(gz,Encoding.UTF8))
                using(var frames=Writer(outName+"Frames.csv"))using(var parts=Writer(outName+"Parts.csv"))
                using(var neg=Writer(outName+"Negative.csv")){
                    if(Encoding.ASCII.GetString(br.ReadBytes(8))!="KST41W02")throw new InvalidDataException("Reference version");
                    int nb=br.ReadInt32();summary.referenceBones=nb;
                    var names=new string[nb];var parent=new string[nb];var bind=new Vector3[nb];var bones=new Transform[nb];
                    var transforms=model.GetComponentsInChildren<Transform>(true);
                    for(int j=0;j<nb;j++){
                        names[j]=S(br);parent[j]=S(br);bind[j]=V(br);
                        var candidates=transforms.Where(t=>t.name==names[j]).ToArray();
                        if(candidates.Length!=1){if(summary.findings.Count<12)summary.findings.Add("Unique transform required: "+names[j]);continue;}
                        bones[j]=candidates[0];summary.foundBones++;
                        var par=bones[j].parent;
                        if(j==0){
                            if(!par||par.name!="Keystone")summary.findings.Add("Root immediate parent is not Keystone. Verify FBX hierarchy.");
                        }else if(!par||par.name!=parent[j])summary.parentErrors++;
                    }
                    if(!bones[0])throw new InvalidDataException("No Root transform.");
                    float lowest=float.MaxValue;int axis=0;
                    for(int a=0;a<8;a++){
                        float cost=0;
                        for(int j=0;j<nb;j++)if(bones[j])cost+=(bones[j].position-ConvertAxes(bind[j],a)).sqrMagnitude;
                        if(cost<lowest){axis=a;lowest=cost;}
                    }
                    summary.basis=Axes[axis];if(axis>=4)summary.findings.Add("Unexpected handedness; check for scene mirroring.");
                    for(int j=0;j<nb;j++)if(bones[j])summary.maxBindBoneMM=Math.Max(summary.maxBindBoneMM,(ConvertAxes(bind[j],axis)-bones[j].position).magnitude*1000);
                    var skins=model.GetComponentsInChildren<SkinnedMeshRenderer>(true);
                    summary.renderers=skins.Length;summary.parts=br.ReadInt32();
                    for(int j=0;j<summary.parts;j++){
                        var m=ReadPart(br,axis);pieces.Add(m);
                        var candidates=skins.Where(r=>r.name==m.name).ToArray();
                        if(candidates.Length!=1)throw new InvalidDataException("Missing or duplicate skinned mesh "+m.name);
                        m.skin=candidates[0];Map(m,bones,summary);
                    }
                    if(summary.bindMissing>0)summary.findings.Add("Unmatched source vertices. Inspect rest, unit scale, welds and UV seams.");
                    int packetCount=br.ReadInt32();
                    frames.WriteLine("source_frame,seconds,dense,covered,mm_rms,mm_peak,worst_mesh,vertex,root_mm,bone_peak_mm,coefficient_peak_pct,sole_L_mm,sole_R_mm");
                    neg.WriteLine("source_frame,mesh,channel,reference_percent,actual_percent,error_pct_points,critical");
                    parts.WriteLine("mesh,source_vertices,unity_vertices,matched,split_or_tied,tied_candidates,unmatched_unity,rest_peak_mm,weight_peak,uv_peak,normal_count,color_count,reference_keys,unity_keys,compared,mm_rms,mm_peak,worst_frame,worst_vertex");
                    Vector3 rootStart=Vector3.zero,walkStart=Vector3.zero;
                    byte[] discard=new byte[1000000];
                    for(int block=0;block<packetCount;block++){
                        int f=br.ReadInt32();bool dense=br.ReadInt32()==1;bool use=f>=first&&f<=last;
                        float sec=(f-zero)/24f;
                        if(use&&clip)clip.SampleAnimation(model,sec);
                        float rootError=0,bonePeak=0,shapePeak=0;Vector3 root=Vector3.zero;
                        for(int j=0;j<nb;j++){
                            Vector3 refPoint=V(br);if(j==0)root=refPoint;
                            if(!use||!bones[j])continue;
                            float de=(bones[j].position-ConvertAxes(refPoint,axis)).magnitude*1000;
                            if(j==0)rootError=de;bonePeak=Math.Max(bonePeak,de);
                        }
                        if(use){
                            Vector3 floor=Vector3.Scale(bones[0].position,new Vector3(1,0,1));
                            if(f==701)rootStart=floor;if(f==1092)walkStart=floor;
                            if(f==1276)summary.rootXZMetres=(floor-rootStart).magnitude;
                            if(f==1246)summary.walkXZMetres=(floor-walkStart).magnitude;
                            summary.maxPoseBoneMM=Math.Max(summary.maxPoseBoneMM,bonePeak);
                            summary.rootDeltaPeakMM=Math.Max(summary.rootDeltaPeakMM,rootError);
                            if(rootError>.5f)summary.wrongRootFrames++;
                        }
                        string worst="";var local=new Stats();float soleL=1e6f,soleR=1e6f;
                        foreach(var m in pieces){
                            int n=dense?m.points.Length:m.sample.Length;
                            if(!use){
                                int unread=(dense?12:6)*n+4*m.keyIndices.Length;
                                while(unread>0){int got=br.Read(discard,0,Math.Min(unread,discard.Length));if(got==0)throw new EndOfStreamException();unread-=got;}
                                continue;
                            }
                            m.skin.BakeMesh(m.baked,false);
                            m.baked.GetVertices(m.buffer);var tr=m.skin.transform.localToWorldMatrix;
                            if(m.buffer.Count!=m.skin.sharedMesh.vertexCount)throw new InvalidDataException("BakeMesh count mismatch "+m.name);
                            if(m.name=="Game_0962"||m.name=="Game_0964"){
                                float y=1e6f;foreach(var v in m.buffer)y=Math.Min(y,tr.MultiplyPoint3x4(v).y);
                                if(m.name=="Game_0962")soleL=y*1000;else soleR=y*1000;
                            }
                            for(int i=0;i<n;i++){
                                Vector3 expected=dense?V(br):root+new Vector3(br.ReadInt16(),br.ReadInt16(),br.ReadInt16())/16384f;
                                expected=ConvertAxes(expected,axis);
                                int index=dense?i:m.sample[i];var links=m.points[index].targets;summary.sampled++;
                                if(links.Count==0)continue;
                                summary.covered++;if(links.Count>1)summary.splitSamples++;
                                float mm=0;
                                foreach(int u in links)mm=Math.Max(mm,1000*(tr.MultiplyPoint3x4(m.buffer[u])-expected).magnitude);
                                if(float.IsNaN(mm)||float.IsInfinity(mm))throw new InvalidDataException("Non-finite vertex "+m.name);
                                if(mm>local.peak)worst=m.name;
                                m.stats.Add(mm,f,index);world.Add(mm,f,index);local.Add(mm,f,index);
                                histogram[Math.Min(10001,Mathf.CeilToInt(mm*100))]++;
                            }
                            for(int i=0;i<m.keyIndices.Length;i++){
                                float expected=br.ReadSingle();
                                if(m.keyIndices[i]<0)continue;
                                float actual=m.skin.GetBlendShapeWeight(m.keyIndices[i]);
                                if(float.IsNaN(actual)||float.IsInfinity(actual))throw new InvalidDataException("Non-finite shape "+m.name);
                                float d=Math.Abs(expected-actual);bool critical=Critical(f,m.shapeNames[i]);
                                shapePeak=Math.Max(shapePeak,d);
                                if(d>.05f)summary.coefficientErrors++;
                                if(expected<-.001f){
                                    summary.negativeChecks++;
                                    if(actual>=0)summary.missingNegative++;
                                    if(d>.05f)summary.negativeErrors++;
                                }
                                if(d>.05f||critical)neg.WriteLine(Format(f,m.name,m.shapeNames[i],Num(expected),Num(actual),Num(d),critical));
                            }
                        }
                        if(!use)continue;
                        summary.frames++;
                        if(local.peak>1||local.Rms>.25||local.n==0||bonePeak>1||rootError>.5f||shapePeak>.05f)summary.badFrames++;
                        summary.maxShapePctError=Math.Max(summary.maxShapePctError,shapePeak);
                        frames.WriteLine(Format(f,Num(sec),dense,local.n,Num(local.Rms),Num(local.peak),worst,local.worstVertex,Num(rootError),Num(bonePeak),Num(shapePeak),Num(soleL),Num(soleR)));
                    }
                    foreach(var m in pieces){
                        var mesh=m.skin.sharedMesh;
                        parts.WriteLine(Format(m.name,m.points.Length,mesh.vertexCount,m.matched,m.split,m.ambiguous,m.unexpected,Num(m.restMM),Num(m.maxW),Num(m.maxUv),mesh.normals.Length,mesh.colors32.Length,m.keyIndices.Length,mesh.blendShapeCount,m.stats.n,Num(m.stats.Rms),Num(m.stats.peak),m.stats.worstFrame,m.stats.worstVertex));
                    }
                    summary.peakVertexMM=world.peak;summary.vertexRMSmm=world.Rms;
                    int cum=0;
                    for(int i=0;i<histogram.Length;i++){cum+=histogram[i];if(cum>=.95*world.n){summary.p95UpperMM=i>10000?-1:i*.01;break;}}
                    if(summary.foundBones!=156||summary.parentErrors>0||summary.maxBindBoneMM>1)summary.findings.Add("Hierarchy or bind pose differs.");
                    if(summary.renderers!=131||summary.shapeCount!=404||summary.fitCount!=366||summary.missingShapes!=0)summary.findings.Add("Renderer or shape inventory differs.");
                    if(summary.maxInfluences>4||summary.invalidWeights>0||summary.peakWeightDelta>.0003||summary.uvMismatch>0||summary.unmatchedUnityVertices>0)
                        summary.findings.Add("Mapping, weights or UV failed; inspect per-piece report.");
                    if(first==701&&(summary.negativeChecks!=105291||Math.Abs(summary.rootXZMetres-5.510170874)>.001||Math.Abs(summary.walkXZMetres-5.474554851)>.001))
                        summary.findings.Add("Root trajectory or negative sample coverage differs.");
                    if(summary.frames!=last-first+1||summary.badFrames>0||summary.covered!=summary.sampled||summary.covered==0||summary.missingNegative>0)
                        summary.findings.Add("Incomplete verification or deformation beyond thresholds.");
                    summary.status=summary.findings.Count==0?"PASS":"FAIL";
                }
            } catch(Exception ex) {
                summary.status="ERROR";summary.findings.Add(ex.ToString());throw;
            } finally {
                foreach(var m in pieces)if(m.baked)UnityEngine.Object.DestroyImmediate(m.baked);
                File.WriteAllText(outName+"Audit.json",JsonUtility.ToJson(summary,true),new UTF8Encoding(false));
                Debug.Log("Keystone Blender world audit "+prefix+" "+summary.status+"; "+outName+"Audit.json");
            }
        }
    }
}
#endif

