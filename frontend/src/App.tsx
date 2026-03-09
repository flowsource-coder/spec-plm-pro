import { useState, useEffect } from "react";
import axios from "axios";
import { cn } from "@/lib/utils";
import { 
  Plus, 
  Trash2, 
  Package, 
  RefreshCw, 
  Download,
  Layers,
  Edit3,
  Save,
  FileDown,
  FileUp,
  ArrowLeft,
  GripVertical
} from "lucide-react";

// --- Types ---
interface Category {
  id: number;
  name: string;
  schema_def: Record<string, string>;
}

interface Product {
  id: string;
  model_name: string;
  status: string;
  data: Record<string, any>;
  category_id: number;
  current_version: string;
}

interface CompanyInfo {
  company_name: string;
  logo_path?: string;
  contact_email: string;
  website: string;
  address: string;
}

interface Block {
  id: string;
  type: 'heading' | 'text' | 'table' | 'image' | 'curve' | 'imageGrid';
  content?: string;
  title?: string;
  caption?: string;  // For image captions
  data?: string[][];
  src?: string;
  originalId?: string;
  // For image grid
  images?: { src: string; title: string }[];
  // Format options
  bold?: boolean;
  italic?: boolean;
  underline?: boolean;
  fontSize?: number;
  textAlign?: 'left' | 'center' | 'right';
  color?: string;
  bgColor?: string;
}

// --- Components ---
function Button({ className, variant = "primary", size = "md", ...props }: React.ButtonHTMLAttributes<HTMLButtonElement> & { variant?: "primary" | "secondary" | "danger" | "success" | "ghost", size?: "sm" | "md" | "lg" }) {
  const variants = {
    primary: "bg-indigo-600 text-white hover:bg-indigo-700",
    secondary: "bg-white text-gray-700 border border-gray-300 hover:bg-gray-50",
    danger: "bg-red-600 text-white hover:bg-red-700",
    success: "bg-emerald-600 text-white hover:bg-emerald-700",
    ghost: "bg-transparent text-gray-500 hover:bg-gray-100 hover:text-gray-700"
  };
  const sizes = { sm: "px-2.5 py-1.5 text-xs", md: "px-4 py-2 text-sm", lg: "px-6 py-3 text-base" };
  return <button className={cn("inline-flex items-center justify-center font-medium rounded-md shadow-sm transition-all focus:outline-none focus:ring-2 focus:ring-offset-2 focus:ring-indigo-500 disabled:opacity-50", variants[variant], sizes[size], className)} {...props} />;
}

function Input({ className, ...props }: React.InputHTMLAttributes<HTMLInputElement>) {
  return <input className={cn("block w-full px-2 py-1 border border-gray-300 rounded-md shadow-sm placeholder-gray-400 focus:outline-none focus:ring-indigo-500 text-xs", className)} {...props} />;
}

// --- Main App ---
function App() {
  const [activeTab, setActiveTab] = useState<"products" | "categories" | "settings">("products");
  const [categories, setCategories] = useState<Category[]>([]);
  const [products, setProducts] = useState<Product[]>([]);
  const [companyInfo, setCompanyInfo] = useState<CompanyInfo>({ company_name: "", contact_email: "", website: "", address: "" });
  const [selectedCategory, setSelectedCategory] = useState<number | null>(null);
  const [canvasTitle, setCanvasTitle] = useState("未命名规格书");
  const [newCatName, setNewCatName] = useState("");
  const [loading, setLoading] = useState(false);
  const [convertedFile, setConvertedFile] = useState<{filename: string; download_url: string; blocks?: Block[]; docx_b64?: string} | null>(null);
  const [addedBlockIds, setAddedBlockIds] = useState<Set<string>>(new Set());
  const [canvasBlocks, setCanvasBlocks] = useState<Block[]>([]);
  const [draggedBlock, setDraggedBlock] = useState<string | null>(null);
  const [editingProductId, setEditingProductId] = useState<string | null>(null);
  const [viewMode, setViewMode] = useState<"list" | "edit">("list");
  const [leftPanelView, setLeftPanelView] = useState<"card" | "doc">("doc");
  const [wordHtml, setWordHtml] = useState<string | null>(null);
  const [loadingHtml, setLoadingHtml] = useState(false);

  useEffect(() => { fetchCategories(); fetchProducts(); fetchCompanyInfo(); }, []);

  async function fetchCategories() {
    try { const res = await axios.get("/api/categories"); setCategories(res.data); if (res.data.length > 0 && !selectedCategory) setSelectedCategory(res.data[0].id); } catch (err) { console.error(err); }
  }
  async function fetchProducts() { setLoading(true); try { const res = await axios.get("/api/products"); setProducts(res.data); } catch (err) { console.error(err); } finally { setLoading(false); } }
  async function fetchCompanyInfo() { try { const res = await axios.get("/api/company"); setCompanyInfo(res.data); } catch (err) { console.error(err); } }

  async function handleFileUpload(e: React.ChangeEvent<HTMLInputElement>) {
    const file = e.target.files?.[0];
    if (!file) return;
    if (file.name.toLowerCase().endsWith('.pdf')) {
      setLoading(true);
      try {
        const formData = new FormData();
        formData.append('file', file);
        
        // Step 1: Get text, tables and DOCX first
        const res = await axios.post('/api/convert-pdf', formData);
        
        // Step 2: Get curves using YOLO
        const yoloRes = await axios.post('/api/extract-figures-yolo', formData);
        
        if (res.data.success) {
          // Merge YOLO curves into blocks
          const allBlocks = [...(res.data.blocks || [])];
          
          if (yoloRes.data?.images) {
            yoloRes.data.images.forEach((img: any, idx: number) => {
              allBlocks.push({
                id: `curve_${idx}`,
                type: 'curve',
                src: `data:image/png;base64,${img.image_b64}`,
                title: `曲线 ${idx + 1} (页${img.page})`
              });
            });
          }
          
          setConvertedFile({...res.data, blocks: allBlocks});
          
          // Don't auto-add to canvas - let user choose from left panel
          // Just clear canvas for new upload
          setCanvasBlocks([]);
          setAddedBlockIds(new Set());
          
          const parseRes = await axios.post("/api/parse-file", formData);
          if (parseRes.data.parsed_data?.model_name) setCanvasTitle(parseRes.data.parsed_data.model_name);
        } else { alert(res.data.error || 'Conversion failed'); }
      } catch (err) { console.error(err); } finally { setLoading(false); }
    }
  }

  const startEdit = (prod: Product) => {
    setEditingProductId(prod.id); 
    setCanvasTitle(prod.model_name); 
    setSelectedCategory(prod.category_id);
    
    // Load canvas blocks if they exist in product data
    if (prod.data && typeof prod.data === 'object' && prod.data.canvas_blocks) {
      setCanvasBlocks(prod.data.canvas_blocks);
    } else {
      setCanvasBlocks([]);
    }
    
    setViewMode("edit");
  };

  const resetForm = () => {
    setEditingProductId(null); 
    setCanvasTitle("未命名规格书"); 
    setCanvasBlocks([]); 
    setAddedBlockIds(new Set());
    setConvertedFile(null);  // Clear previous PDF
    // Set default category if available
    if (categories.length > 0) {
      setSelectedCategory(categories[0].id);
    } else {
      setSelectedCategory(null);
    }
    // Don't change viewMode - let the caller decide
  };

  async function handleDeleteProduct(productId: string) {
    if (!confirm("Delete product?")) return;
    try { await axios.delete(`/api/products/${productId}`); await fetchProducts(); } catch (err) { console.error(err); }
  }

  async function handleCreateCategory(e: React.FormEvent) {
    e.preventDefault();
    if (!newCatName) return;
    try { await axios.post("/api/categories", { name: newCatName, schema_def: { "type": "technical" } }); setNewCatName(""); await fetchCategories(); } catch (err) { console.error(err); }
  }

  async function handleUpdateCompany(e: React.FormEvent) {
    e.preventDefault();
    try { await axios.patch("/api/company", companyInfo); alert("Saved!"); } catch (err) { console.error(err); }
  }

  async function handleGenerateSpec(productId: string) {
    setLoading(true);
    try {
      const res = await axios.post(`/api/products/${productId}/generate`, {}, { responseType: 'blob' });
      const url = window.URL.createObjectURL(new Blob([res.data]));
      const link = document.createElement('a'); link.href = url; link.setAttribute('download', `spec_${productId}.docx`); document.body.appendChild(link); link.click(); link.remove();
    } catch (err) { console.error(err); alert("生成失败"); } finally { setLoading(false); }
  }

  async function handleGeneratePDF(productId: string) {
    setLoading(true);
    try {
      const res = await axios.post(`/api/products/${productId}/generate_pdf`, {}, { responseType: 'blob' });
      const url = window.URL.createObjectURL(new Blob([res.data]));
      const link = document.createElement('a'); link.href = url; link.setAttribute('download', `spec_${productId}.pdf`); document.body.appendChild(link); link.click(); link.remove();
    } catch (err) { console.error(err); alert("生成失败"); } finally { setLoading(false); }
  }

  return (
    <div className="min-h-screen bg-gray-50 font-sans text-gray-900 pb-20">
      <nav className="bg-indigo-900 shadow-lg sticky top-0 z-50 text-white">
        <div className="max-w-screen-2xl mx-auto px-4 sm:px-6 lg:px-8 flex justify-between h-16 items-center">
          <div className="flex items-center gap-10">
            <div className="flex items-center"><Layers className="h-8 w-8 text-indigo-300" /><span className="ml-2 text-xl font-black tracking-tight uppercase">PLM Pro</span></div>
            <div className="flex space-x-8">
              <button onClick={() => { setActiveTab("products"); setViewMode("list"); }} className={cn("text-xs font-bold uppercase tracking-widest", activeTab === "products" ? "text-white underline decoration-4 underline-offset-8" : "text-indigo-200")}>Products</button>
              <button onClick={() => setActiveTab("categories")} className={cn("text-xs font-bold uppercase tracking-widest", activeTab === "categories" ? "text-white underline decoration-4 underline-offset-8" : "text-indigo-200")}>Templates</button>
              <button onClick={() => setActiveTab("settings")} className={cn("text-xs font-bold uppercase tracking-widest", activeTab === "settings" ? "text-white underline decoration-4 underline-offset-8" : "text-indigo-200")}>Brand</button>
            </div>
          </div>
          <Button variant="ghost" size="sm" onClick={() => {fetchCategories(); fetchProducts(); fetchCompanyInfo();}}><RefreshCw className={cn("h-4 w-4", loading && "animate-spin")} /></Button>
        </div>
      </nav>

      <main className="max-w-screen-2xl mx-auto py-8 px-4 sm:px-6 lg:px-8">
        {activeTab === "products" && viewMode === "list" && (
          <div className="space-y-6">
            <div className="flex justify-between items-center">
              <h1 className="text-2xl font-black text-gray-900 uppercase">Products</h1>
              <Button onClick={() => { resetForm(); setViewMode("edit"); }}><Plus className="h-4 w-4 mr-2" /> Add Product</Button>
            </div>
            <div className="bg-white rounded-xl border border-gray-200 overflow-hidden shadow-sm">
              <table className="min-w-full divide-y divide-gray-200">
                <thead className="bg-gray-50">
                  <tr>
                    <th className="px-6 py-3 text-left text-[10px] font-black text-gray-500 uppercase tracking-widest">产品料号</th>
                    <th className="px-6 py-3 text-left text-[10px] font-black text-gray-500 uppercase tracking-widest">Summary</th>
                    <th className="px-6 py-3 text-left text-[10px] font-black text-gray-500 uppercase tracking-widest">版本</th>
                    <th className="px-6 py-3 text-right text-[10px] font-black text-gray-500 uppercase tracking-widest">Action</th>
                  </tr>
                </thead>
                <tbody className="bg-white divide-y divide-gray-200">
                  {products.map((prod) => {
                    let summary = "-";
                    if (prod.data && typeof prod.data === 'object') {
                      // Check for canvas_blocks (new format)
                      if (prod.data.canvas_blocks && Array.isArray(prod.data.canvas_blocks)) {
                        const blocks = prod.data.canvas_blocks;
                        const headings = blocks.filter((b: any) => b.type === 'heading').map((b: any) => b.content).filter(Boolean);
                        const texts = blocks.filter((b: any) => b.type === 'text').map((b: any) => b.content).filter(Boolean);
                        if (headings.length > 0) {
                          summary = headings.join(", ");
                        } else if (texts.length > 0) {
                          summary = texts[0]?.substring(0, 80) || "-";
                        }
                      } else {
                        // Old format
                        const summaryKey = Object.keys(prod.data).find(k => k.toLowerCase().includes("summary"));
                        if (summaryKey && Array.isArray(prod.data[summaryKey])) {
                          summary = prod.data[summaryKey].map((f: any) => f.key + ": " + (f.value || f.typ)).join(", ");
                          if (summary.length > 80) summary = summary.substring(0, 80) + "...";
                        }
                      }
                    }
                    return (
                      <tr key={prod.id} className="hover:bg-gray-50 transition-colors">
                        <td className="px-6 py-4 whitespace-nowrap">
                          <div className="text-sm font-black text-gray-900">{prod.model_name}</div>
                          <div className="text-xs text-gray-500">{categories.find(c => c.id === prod.category_id)?.name}</div>
                        </td>
                        <td className="px-6 py-4"><div className="text-xs text-gray-500 max-w-xs truncate">{summary}</div></td>
                        <td className="px-6 py-4 whitespace-nowrap"><span className="px-2 inline-flex text-xs leading-5 font-semibold rounded-full bg-indigo-100 text-indigo-800">v{prod.current_version}</span></td>
                        <td className="px-6 py-4 whitespace-nowrap text-right text-sm font-medium">
                          <div className="flex justify-end gap-2">
                            <Button variant="ghost" size="sm" title="Generate PDF" onClick={() => handleGeneratePDF(prod.id)} className="text-indigo-600"><FileDown className="h-4 w-4" /></Button>
                            <Button variant="ghost" size="sm" title="Generate Word" onClick={() => handleGenerateSpec(prod.id)} className="text-indigo-600"><Download className="h-4 w-4" /></Button>
                            <Button variant="ghost" size="sm" title="Edit" onClick={() => startEdit(prod)} className="text-indigo-600"><Edit3 className="h-4 w-4" /></Button>
                            <Button variant="ghost" size="sm" title="Delete" onClick={() => handleDeleteProduct(prod.id)} className="text-red-500"><Trash2 className="h-4 w-4" /></Button>
                          </div>
                        </td>
                      </tr>
                    );
                  })}
                </tbody>
              </table>
              {products.length === 0 && (
                <div className="text-center py-20 bg-gray-50/50">
                  <Package className="h-12 w-12 text-gray-300 mx-auto mb-4" />
                  <p className="text-sm font-bold text-gray-400 uppercase tracking-widest">No products</p>
                </div>
              )}
            </div>
          </div>
        )}

        {activeTab === "products" && viewMode === "edit" && (
          <div className="space-y-6">
            <div className="flex items-center gap-4 mb-8">
              <Button variant="ghost" onClick={() => setViewMode("list")} className="rounded-full h-10 w-10 p-0"><ArrowLeft className="h-5 w-5" /></Button>
              <h1 className="text-2xl font-black text-gray-900 uppercase">{editingProductId ? "Edit Product" : "New Product Specification"}</h1>
            </div>

            <div className="grid grid-cols-1 xl:grid-cols-12 gap-8">
              {/* Left: Raw Materials */}
              <div className="xl:col-span-6">
                <div className="max-h-[calc(100vh-200px)] overflow-y-auto sticky top-24">
                  <div className="bg-white rounded-lg shadow-lg overflow-hidden border border-gray-200">
                    <div className="bg-gradient-to-r from-indigo-600 to-blue-700 px-6 py-4">
                      <div className="flex items-center justify-between">
                        <div>
                          <h1 className="text-lg font-black text-white uppercase tracking-wide">原材料 (全部内容)</h1>
                          <p className="text-indigo-200 text-xs mt-1">拖拽内容到右边画板</p>
                        </div>
                        <div className="flex items-center gap-2">
                          {convertedFile && (
                            <button onClick={async () => {
                              if (leftPanelView === "card" && !wordHtml && convertedFile) {
                                setLoadingHtml(true);
                                try {
                                  // Convert Word to HTML
                                  const docxBytes = Uint8Array.from(atob(convertedFile.docx_b64 || ''), c => c.charCodeAt(0));
                                  const blob = new Blob([docxBytes], { type: "application/vnd.openxmlformats-officedocument.wordprocessingml.document" });
                                  const formData = new FormData();
                                  formData.append("file", blob, "document.docx");
                                  
                                  const response = await fetch("http://localhost:8000/get-word-html", {
                                    method: "POST",
                                    body: formData
                                  });
                                  const data = await response.json();
                                  if (data.html) setWordHtml(data.html);
                                } catch (e) { console.error(e); }
                                setLoadingHtml(false);
                              }
                              setLeftPanelView(leftPanelView === "card" ? "doc" : "card");
                            }} className="bg-white/20 hover:bg-white/30 text-white px-3 py-1.5 rounded-lg text-xs font-bold">
                              {leftPanelView === "card" ? "📄 文档" : "🃏 卡片"}
                            </button>
                          )}
                          {convertedFile && (
                            <button onClick={() => { const link = document.createElement('a'); link.href = convertedFile.download_url; link.target = '_blank'; link.download = convertedFile.filename; document.body.appendChild(link); link.click(); document.body.removeChild(link); }} className="bg-white text-indigo-600 px-3 py-1.5 rounded-lg text-xs font-bold hover:bg-indigo-50">Download</button>
                          )}
                        </div>
                      </div>
                    </div>
                    <div className="p-4">
                      {!convertedFile ? (
                        <div className="text-center py-12 border-2 border-dashed border-gray-200 rounded-xl">
                          <FileUp className="h-12 w-12 text-gray-300 mx-auto mb-4" />
                          <p className="text-gray-500 font-medium mb-2">上传PDF规格书</p>
                          <label className="inline-flex items-center gap-2 bg-indigo-600 hover:bg-indigo-700 text-white px-4 py-2 rounded-lg cursor-pointer transition-colors">
                            <FileUp className="h-4 w-4" /><span className="text-sm font-bold">Select PDF</span>
                            <input type="file" className="hidden" accept=".pdf" onChange={handleFileUpload} />
                          </label>
                          {loading && <RefreshCw className="h-5 w-5 animate-spin text-indigo-600 mx-auto mt-4" />}
                        </div>
                      ) : leftPanelView === "doc" ? (
                        // Word 文档格式展示 - HTML渲染
                        loadingHtml ? (
                          <div className="text-center py-12">
                            <RefreshCw className="h-8 w-8 animate-spin text-indigo-600 mx-auto" />
                            <p className="text-gray-500 mt-2">加载Word文档...</p>
                          </div>
                        ) : wordHtml ? (
                          <div 
                            className="bg-white border border-gray-300 rounded-lg p-4 shadow-sm overflow-auto"
                            style={{height: '70vh'}}
                            dangerouslySetInnerHTML={{__html: wordHtml}}
                          />
                        ) : (
                          // Fallback to block view - 使用块渲染
                          <div className="space-y-4">
                          {convertedFile.blocks && (
                            <div className="space-y-3">
                              {convertedFile.blocks.filter(b => !addedBlockIds.has(b.id)).map((block) => (
                                <div key={block.id} onClick={() => {
                                  const newBlock = {...block, id: "canvas_" + Date.now(), originalId: block.id};
                                  setCanvasBlocks([...canvasBlocks, newBlock]);
                                  setAddedBlockIds(new Set(addedBlockIds).add(block.id));
                                }} className="mb-3 hover:bg-indigo-50 cursor-pointer group border border-gray-200 rounded-lg p-3">
                                  <span className="text-xs bg-indigo-100 text-indigo-700 px-2 py-0.5 rounded">
                                    {block.type === 'heading' && '标题'}{block.type === 'text' && '文本'}{block.type === 'table' && '表格'}{block.type === 'image' && '图片'}{block.type === 'curve' && '曲线'}
                                  </span>
                                  {block.type === 'heading' && <div className="font-bold text-sm mt-2">{block.content}</div>}
                                  {block.type === 'text' && <div className="text-gray-700 whitespace-pre-wrap mt-1">{block.content}</div>}
                                  {block.type === 'table' && block.data && (
                                    <table className="min-w-full border mt-2 text-xs">
                                      <tbody>
                                        {block.data.map((row, rIdx) => (
                                          <tr key={rIdx} className={rIdx === 0 ? "bg-gray-200 font-bold" : ""}>
                                            {row.map((cell, cIdx) => (<td key={cIdx} className="px-2 py-1 border">{cell}</td>))}
                                          </tr>
                                        ))}
                                      </tbody>
                                    </table>
                                  )}
                                  {(block.type === 'image' || block.type === 'curve') && block.src && (
                                    <img src={block.src} alt={block.title} className="max-w-full h-auto mt-2" style={{maxHeight: '200px'}} />
                                  )}
                                  <div className="hidden group-hover:block text-center mt-2">
                                    <span className="text-xs bg-indigo-600 text-white px-2 py-1 rounded">+ 点击添加</span>
                                  </div>
                                </div>
                              ))}
                            </div>
                          )}
                          </div>
                        )
                      ) : (
                        <div className="space-y-4">
                          {convertedFile.blocks && (
                            <div className="space-y-3">
                              {convertedFile.blocks.filter(b => !addedBlockIds.has(b.id)).map((block) => (
                                <div key={block.id} draggable onDragStart={() => setDraggedBlock(block.id)} className={cn("border rounded-lg p-3 cursor-grab bg-white hover:border-indigo-300 transition-all", draggedBlock === block.id ? "border-indigo-300 opacity-50" : "border-gray-200")}>
                                  <div className="flex items-center justify-between mb-2">
                                    <div className="flex items-center gap-2">
                                      <span className={cn("text-xs font-bold px-2 py-0.5 rounded", block.type === 'heading' && "bg-indigo-100 text-indigo-700", block.type === 'text' && "bg-gray-100 text-gray-700", block.type === 'table' && "bg-green-100 text-green-700", block.type === 'image' && "bg-blue-100 text-blue-700", block.type === 'curve' && "bg-orange-100 text-orange-700", block.type === 'imageGrid' && "bg-purple-100 text-purple-700")}>
                                        {block.type === 'heading' && '标题'}{block.type === 'text' && '文本'}{block.type === 'table' && '表格'}{block.type === 'image' && '图片'}{block.type === 'curve' && '曲线'}{block.type === 'imageGrid' && '图片网格'}
                                      </span>
                                    </div>
                                    <button 
                                      onClick={() => {
                                        const newBlock = {...block, id: "canvas_" + Date.now(), originalId: block.id};
                                        setCanvasBlocks([...canvasBlocks, newBlock]);
                                        setAddedBlockIds(new Set(addedBlockIds).add(block.id));
                                      }}
                                      className="text-indigo-600 hover:bg-indigo-50 p-1 rounded"
                                      title="添加到画板"
                                    >
                                      <Plus className="h-4 w-4" />
                                    </button>
                                  </div>
                                  {block.type === 'heading' && <div className="font-bold text-sm pl-6">{block.content}</div>}
                                  {block.type === 'text' && <div className="text-xs text-gray-600 pl-6 whitespace-pre-wrap">{block.content}</div>}
                                  {block.type === 'table' && block.data && (
                                    <div className="pl-6 overflow-x-auto">
                                      <table className="min-w-full text-xs border border-gray-300">
                                        <tbody>
                                          {block.data.map((row, rIdx) => (
                                            <tr key={rIdx} className={rIdx === 0 ? "bg-gray-100" : ""}>
                                              {row.map((cell, cellIdx) => (<td key={cellIdx} className="px-3 py-2 border border-gray-200">{cell}</td>))}
                                            </tr>
                                          ))}
                                        </tbody>
                                      </table>
                                    </div>
                                  )}
                                  {(block.type === 'image' || block.type === 'curve') && block.src && <div className="pl-6 border border-gray-200 rounded p-2 bg-gray-50 flex gap-2">
                                    <img src={block.src} alt={block.title} className="max-w-full h-auto rounded" style={{maxHeight: '300px'}} />
                                    <div className="flex flex-col gap-1">
                                      <button 
                                        onClick={() => {
                                          const newBlock = {...block, id: "canvas_" + Date.now(), originalId: block.id};
                                          setCanvasBlocks([...canvasBlocks, newBlock]);
                                          setAddedBlockIds(new Set(addedBlockIds).add(block.id));
                                        }}
                                        className="text-xs bg-indigo-600 text-white px-2 py-1 rounded hover:bg-indigo-700"
                                        title={block.type === 'curve' ? "添加曲线" : "添加图片"}
                                      >
                                        + {block.type === 'curve' ? '曲线' : '图片'}
                                      </button>
                                      <button 
                                        onClick={() => {
                                          // Find all imageGrids
                                          const imageGrids = canvasBlocks.filter(b => b.type === 'imageGrid');
                                          if (imageGrids.length === 0) {
                                            // Create new image grid
                                            const newBlock = { 
                                              id: "canvas_" + Date.now(), 
                                              type: 'imageGrid' as const, 
                                              images: [{ src: block.src || '', title: block.title || '' }],
                                              originalId: block.id
                                            };
                                            setCanvasBlocks([...canvasBlocks, newBlock]);
                                          } else if (imageGrids.length === 1) {
                                            // Add to existing grid
                                            const gridIdx = canvasBlocks.findIndex(b => b.type === 'imageGrid');
                                            let newCanvas = [...canvasBlocks];
                                            newCanvas[gridIdx].images = [...(newCanvas[gridIdx].images || []), { src: block.src || '', title: block.title || '' }];
                                            setCanvasBlocks(newCanvas);
                                          }
                                          // If multiple grids, the dropdown will handle it
                                          setAddedBlockIds(new Set(addedBlockIds).add(block.id));
                                        }}
                                        className="text-xs bg-purple-600 text-white px-2 py-1 rounded hover:bg-purple-700"
                                        title="添加到图片网格"
                                      >
                                        + 网格 {canvasBlocks.filter(b => b.type === 'imageGrid').length > 1 ? '▼' : ''}
                                      </button>
                                      {canvasBlocks.filter(b => b.type === 'imageGrid').length > 1 && (
                                        <select 
                                          className="text-xs bg-purple-600 text-white px-1 py-1 rounded"
                                          onChange={(e) => {
                                            const gridIdx = parseInt(e.target.value);
                                            let newCanvas = [...canvasBlocks];
                                            newCanvas[gridIdx].images = [...(newCanvas[gridIdx].images || []), { src: block.src || '', title: block.title || '' }];
                                            setCanvasBlocks(newCanvas);
                                            setAddedBlockIds(new Set(addedBlockIds).add(block.id));
                                          }}
                                          onClick={(e) => e.stopPropagation()}
                                        >
                                          <option value="">选择网格...</option>
                                          {canvasBlocks.map((b, idx) => b.type === 'imageGrid' && (
                                            <option key={b.id} value={idx}>网格 {idx + 1} ({(b.images || []).length}张)</option>
                                          ))}
                                        </select>
                                      )}
                                    </div>
                                  </div>}
                                </div>
                              ))}
                            </div>
                          )}
                          <button onClick={() => {setConvertedFile(null); setCanvasBlocks([]); setAddedBlockIds(new Set());}} className="text-xs text-gray-500 hover:text-gray-700">← Upload New PDF</button>
                        </div>
                      )}
                    </div>
                  </div>
                </div>
              </div>

              {/* Right: Canvas */}
              <div className="xl:col-span-6">
                <div className="max-h-[calc(100vh-200px)] overflow-y-auto sticky top-24">
                  <div className="bg-white rounded-lg shadow-lg overflow-hidden border-2 border-indigo-300">
                    <div className="bg-gradient-to-r from-indigo-600 to-blue-700 px-6 py-4">
                      <div 
                        onDragOver={(e) => e.preventDefault()}
                        onDrop={() => {
                          if (draggedBlock && !draggedBlock.startsWith('canvas_')) {
                            const sourceBlock = convertedFile?.blocks?.find(b => b.id === draggedBlock);
                            if (sourceBlock && sourceBlock.type === 'heading') {
                              setCanvasTitle(sourceBlock.content || "未命名规格书");
                            }
                          }
                          setDraggedBlock(null);
                        }}
                      >
                        <div className="flex items-center justify-between">
                          <input 
                            type="text" 
                            value={canvasTitle} 
                            onChange={(e) => setCanvasTitle(e.target.value)}
                            className="text-lg font-black bg-transparent text-white border-none w-full focus:ring-0 placeholder-indigo-300"
                          />
                        </div>
                        <div className="flex items-center gap-2 mt-2">
                          <select 
                            value={selectedCategory || ''} 
                            onChange={(e) => setSelectedCategory(parseInt(e.target.value))}
                            className="text-xs bg-white text-gray-700 rounded px-2 py-1"
                          >
                            <option value="">选择分类</option>
                            {categories.map(cat => (
                              <option key={cat.id} value={cat.id}>{cat.name}</option>
                            ))}
                          </select>
                          <p className="text-indigo-200 text-xs">拖拽左边内容到这里重新组合</p>
                          <button 
                            onClick={async () => {
                              if (canvasBlocks.length === 0) {
                                alert("画板为空，请先添加内容");
                                return;
                              }
                              setLoading(true);
                              try {
                                console.log('Generating Word with blocks:', JSON.stringify({title: canvasTitle, blocks: canvasBlocks}).substring(0, 500));
                                const res = await axios.post('/api/generate-from-canvas', {
                                  title: canvasTitle,
                                  blocks: canvasBlocks
                                }, { responseType: 'blob' });
                                const url = window.URL.createObjectURL(new Blob([res.data]));
                                const link = document.createElement('a');
                                link.href = url;
                                link.setAttribute('download', (canvasTitle || 'spec') + '.docx');
                                document.body.appendChild(link);
                                link.click();
                                link.remove();
                              } catch (err) { 
                                console.error(err); 
                                alert("生成失败"); 
                              } finally { 
                                setLoading(false); 
                              }
                            }}
                            className="bg-white text-indigo-600 px-3 py-1.5 rounded-lg text-xs font-bold hover:bg-indigo-50"
                          >
                            生成Word
                          </button>
                          <button 
                            onClick={async () => {
                              if (canvasBlocks.length === 0) {
                                alert("画板为空，请先添加内容");
                                return;
                              }
                              if (!selectedCategory) {
                                alert("请先选择一个分类");
                                return;
                              }
                              console.log('Saving product:', { title: canvasTitle, blocks: canvasBlocks, category_id: selectedCategory, product_id: editingProductId });
                              setLoading(true);
                              try {
                                const response = await axios.post('/api/products/save-canvas', {
                                  title: canvasTitle,
                                  blocks: canvasBlocks,
                                  category_id: selectedCategory,
                                  product_id: editingProductId
                                });
                                console.log('Save response:', response.data);
                                alert("保存成功！");
                                await fetchProducts();
                                resetForm();
                              } catch (err: any) { 
                                console.error('Save error:', err); 
                                alert("保存失败: " + (err.response?.data?.detail || err.message)); 
                              } finally { 
                                setLoading(false); 
                              }
                            }}
                            className="bg-white text-green-600 px-3 py-1.5 rounded-lg text-xs font-bold hover:bg-green-50 ml-2"
                          >
                            保存产品
                          </button>
                        </div>
                      </div>
                    </div>
                    <div className="p-4 bg-gray-50"
                      style={{ minHeight: '70vh' }}
                      onDragOver={(e) => e.preventDefault()}
                      onDrop={() => {
                        if (draggedBlock && !draggedBlock.startsWith('canvas_')) {
                          const sourceBlock = convertedFile?.blocks?.find(b => b.id === draggedBlock);
                          if (sourceBlock) {
                            const newBlock = {...sourceBlock, id: "canvas_" + Date.now(), originalId: sourceBlock.id};
                            setCanvasBlocks([...canvasBlocks, newBlock]);
                            setAddedBlockIds(new Set(addedBlockIds).add(sourceBlock.id));
                          }
                        }
                        setDraggedBlock(null);
                      }}>
                      {canvasBlocks.length === 0 ? (
                        <div className="text-center py-20 text-gray-400">
                          <p>从左边拖拽内容到这里</p>
                          <p className="text-xs mt-2">或点击下方按钮添加</p>
                          <div className="mt-4 flex gap-2 justify-center flex-wrap">
                            <button 
                              onClick={() => {
                                const newBlock = { id: "canvas_" + Date.now(), type: 'text' as const, content: '' };
                                setCanvasBlocks([...canvasBlocks, newBlock]);
                              }}
                              className="px-3 py-2 bg-indigo-600 text-white rounded-lg text-sm hover:bg-indigo-700"
                            >
                              + 文本
                            </button>
                            <button 
                              onClick={() => {
                                const newBlock = { id: "canvas_" + Date.now(), type: 'heading' as const, content: '新标题' };
                                setCanvasBlocks([...canvasBlocks, newBlock]);
                              }}
                              className="px-3 py-2 bg-indigo-600 text-white rounded-lg text-sm hover:bg-indigo-700"
                            >
                              + 标题
                            </button>
                            <button 
                              onClick={() => {
                                const newBlock = { id: "canvas_" + Date.now(), type: 'table' as const, data: [['参数', '数值'], ['', '']] };
                                setCanvasBlocks([...canvasBlocks, newBlock]);
                              }}
                              className="px-3 py-2 bg-indigo-600 text-white rounded-lg text-sm hover:bg-indigo-700"
                            >
                              + 表格
                            </button>
                            <label className="px-3 py-2 bg-indigo-600 text-white rounded-lg text-sm hover:bg-indigo-700 cursor-pointer">
                              + 图片
                              <input 
                                type="file" 
                                className="hidden" 
                                accept="image/*"
                                onChange={async (e) => {
                                  const file = e.target.files?.[0];
                                  if (!file) return;
                                  const reader = new FileReader();
                                  reader.onload = () => {
                                    const newBlock = { 
                                      id: "canvas_" + Date.now(), 
                                      type: 'image' as const, 
                                      src: reader.result as string,
                                      title: file.name 
                                    };
                                    setCanvasBlocks([...canvasBlocks, newBlock]);
                                  };
                                  reader.readAsDataURL(file);
                                }}
                              />
                            </label>
                            <button 
                              onClick={() => {
                                const newBlock = { id: "canvas_" + Date.now(), type: 'imageGrid' as const, images: [] };
                                setCanvasBlocks([...canvasBlocks, newBlock]);
                              }}
                              className="px-3 py-2 bg-indigo-600 text-white rounded-lg text-sm hover:bg-indigo-700"
                            >
                              + 图片网格
                            </button>
                          </div>
                        </div>
                      ) : (
                        <div className="space-y-3">
                          {canvasBlocks.map((block, cIdx) => (
                            <div key={block.id} draggable onDragStart={() => setDraggedBlock(block.id)} onDragOver={(e) => e.preventDefault()} onDrop={(e) => { e.stopPropagation(); if (draggedBlock && draggedBlock !== block.id) { const newCanvas = [...canvasBlocks]; const fromIdx = newCanvas.findIndex(b => b.id === draggedBlock); const toIdx = newCanvas.findIndex(b => b.id === block.id); if (fromIdx >= 0 && toIdx >= 0) { const [moved] = newCanvas.splice(fromIdx, 1); newCanvas.splice(toIdx, 0, moved); setCanvasBlocks(newCanvas); } } setDraggedBlock(null); }} className="border border-indigo-200 rounded-lg p-3 bg-white">
                              <div className="flex items-center justify-between mb-2">
                                <div className="flex items-center gap-2">
                                  <GripVertical className="h-4 w-4 text-gray-400" />
                                  <span className={cn("text-xs font-bold px-2 py-0.5 rounded", block.type === 'heading' && "bg-indigo-100 text-indigo-700", block.type === 'text' && "bg-gray-100 text-gray-700", block.type === 'table' && "bg-green-100 text-green-700", block.type === 'image' && "bg-blue-100 text-blue-700", block.type === 'imageGrid' && "bg-purple-100 text-purple-700")}>
                                    {block.type === 'heading' && '标题'}{block.type === 'text' && '文本'}{block.type === 'table' && '表格'}{block.type === 'image' && '图片'}{block.type === 'curve' && '曲线'}{block.type === 'imageGrid' && '图片网格 ' + (canvasBlocks.filter(b => b.type === 'imageGrid').indexOf(block) + 1)}
                                  </span>
                                </div>
                                <div className="flex items-center gap-1">
                                  <button 
                                    onClick={() => {
                                      if (cIdx > 0) {
                                        const newCanvas = [...canvasBlocks];
                                        const temp = newCanvas[cIdx];
                                        newCanvas[cIdx] = newCanvas[cIdx - 1];
                                        newCanvas[cIdx - 1] = temp;
                                        setCanvasBlocks(newCanvas);
                                      }
                                    }}
                                    disabled={cIdx === 0}
                                    className={cn("p-1 rounded", cIdx === 0 ? "text-gray-300" : "text-gray-500 hover:text-indigo-600")}
                                  >
                                    <svg className="w-4 h-4" fill="none" stroke="currentColor" viewBox="0 0 24 24"><path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2} d="M5 15l7-7 7 7" /></svg>
                                  </button>
                                  <button 
                                    onClick={() => {
                                      if (cIdx < canvasBlocks.length - 1) {
                                        const newCanvas = [...canvasBlocks];
                                        const temp = newCanvas[cIdx];
                                        newCanvas[cIdx] = newCanvas[cIdx + 1];
                                        newCanvas[cIdx + 1] = temp;
                                        setCanvasBlocks(newCanvas);
                                      }
                                    }}
                                    disabled={cIdx === canvasBlocks.length - 1}
                                    className={cn("p-1 rounded", cIdx === canvasBlocks.length - 1 ? "text-gray-300" : "text-gray-500 hover:text-indigo-600")}
                                  >
                                    <svg className="w-4 h-4" fill="none" stroke="currentColor" viewBox="0 0 24 24"><path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2} d="M19 9l-7 7-7-7" /></svg>
                                  </button>
                                  <button onClick={() => {
                                    const originalId = block.originalId;
                                    setCanvasBlocks(canvasBlocks.filter(b => b.id !== block.id));
                                    if (originalId) {
                                      const newSet = new Set(addedBlockIds);
                                      newSet.delete(originalId);
                                      setAddedBlockIds(newSet);
                                    }
                                  }} className="text-gray-400 hover:text-red-500 ml-2"><Trash2 className="h-4 w-4" /></button>
                                </div>
                              </div>
                              
                              {/* Format toolbar */}
                              {(block.type === 'heading' || block.type === 'text') && (
                                <div className="flex items-center gap-1 mb-2 pb-2 border-b border-gray-100">
                                  <button 
                                    onClick={() => { const newCanvas = [...canvasBlocks]; newCanvas[cIdx] = {...newCanvas[cIdx], bold: !newCanvas[cIdx].bold}; setCanvasBlocks(newCanvas); }}
                                    className={cn("p-1 rounded text-xs", block.bold ? "bg-indigo-600 text-white" : "text-gray-500 hover:bg-gray-100")}
                                    title="粗体"
                                  >
                                    <svg className="w-4 h-4" fill="none" stroke="currentColor" viewBox="0 0 24 24"><path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2} d="M6 4h8a4 4 0 014 4 4 4 0 01-4 4H6z M6 12h9a4 4 0 014 4 4 4 0 01-4 4H6z" /></svg>
                                  </button>
                                  <button 
                                    onClick={() => { const newCanvas = [...canvasBlocks]; newCanvas[cIdx] = {...newCanvas[cIdx], italic: !newCanvas[cIdx].italic}; setCanvasBlocks(newCanvas); }}
                                    className={cn("p-1 rounded text-xs", block.italic ? "bg-indigo-600 text-white" : "text-gray-500 hover:bg-gray-100")}
                                    title="斜体"
                                  >
                                    <svg className="w-4 h-4" fill="none" stroke="currentColor" viewBox="0 0 24 24"><path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2} d="M10 4h4m-2 0v16m-4 0h8" transform="skewX(-10)" /></svg>
                                  </button>
                                  <button 
                                    onClick={() => { const newCanvas = [...canvasBlocks]; newCanvas[cIdx] = {...newCanvas[cIdx], underline: !newCanvas[cIdx].underline}; setCanvasBlocks(newCanvas); }}
                                    className={cn("p-1 rounded text-xs", block.underline ? "bg-indigo-600 text-white" : "text-gray-500 hover:bg-gray-100")}
                                    title="下划线"
                                  >
                                    <svg className="w-4 h-4" fill="none" stroke="currentColor" viewBox="0 0 24 24"><path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2} d="M7 4v7a5 5 0 0010 0V4M5 20h14" /></svg>
                                  </button>
                                  <div className="w-px h-4 bg-gray-300 mx-1"></div>
                                  <button 
                                    onClick={() => { const newCanvas = [...canvasBlocks]; newCanvas[cIdx] = {...newCanvas[cIdx], textAlign: 'left'}; setCanvasBlocks(newCanvas); }}
                                    className={cn("p-1 rounded text-xs", block.textAlign === 'left' ? "bg-indigo-600 text-white" : "text-gray-500 hover:bg-gray-100")}
                                    title="左对齐"
                                  >
                                    <svg className="w-4 h-4" fill="none" stroke="currentColor" viewBox="0 0 24 24"><path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2} d="M4 6h16M4 12h8M4 18h16" /></svg>
                                  </button>
                                  <button 
                                    onClick={() => { const newCanvas = [...canvasBlocks]; newCanvas[cIdx] = {...newCanvas[cIdx], textAlign: 'center'}; setCanvasBlocks(newCanvas); }}
                                    className={cn("p-1 rounded text-xs", block.textAlign === 'center' ? "bg-indigo-600 text-white" : "text-gray-500 hover:bg-gray-100")}
                                    title="居中"
                                  >
                                    <svg className="w-4 h-4" fill="none" stroke="currentColor" viewBox="0 0 24 24"><path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2} d="M4 6h16M8 12h8M4 18h16" /></svg>
                                  </button>
                                  <button 
                                    onClick={() => { const newCanvas = [...canvasBlocks]; newCanvas[cIdx] = {...newCanvas[cIdx], textAlign: 'right'}; setCanvasBlocks(newCanvas); }}
                                    className={cn("p-1 rounded text-xs", block.textAlign === 'right' ? "bg-indigo-600 text-white" : "text-gray-500 hover:bg-gray-100")}
                                    title="右对齐"
                                  >
                                    <svg className="w-4 h-4" fill="none" stroke="currentColor" viewBox="0 0 24 24"><path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2} d="M4 6h16M12 12h8M4 18h16" /></svg>
                                  </button>
                                  <div className="w-px h-4 bg-gray-300 mx-1"></div>
                                  <select 
                                    value={block.fontSize || 12} 
                                    onChange={(e) => { const newCanvas = [...canvasBlocks]; newCanvas[cIdx] = {...newCanvas[cIdx], fontSize: parseInt(e.target.value)}; setCanvasBlocks(newCanvas); }}
                                    className="text-xs border rounded px-1 py-0.5"
                                  >
                                    <option value={10}>10px</option>
                                    <option value={12}>12px</option>
                                    <option value={14}>14px</option>
                                    <option value={16}>16px</option>
                                    <option value={18}>18px</option>
                                    <option value={20}>20px</option>
                                    <option value={24}>24px</option>
                                  </select>
                                  <input 
                                    type="color" 
                                    value={block.color || '#000000'}
                                    onChange={(e) => { const newCanvas = [...canvasBlocks]; newCanvas[cIdx] = {...newCanvas[cIdx], color: e.target.value}; setCanvasBlocks(newCanvas); }}
                                    className="w-6 h-6 rounded cursor-pointer"
                                    title="文字颜色"
                                  />
                                  <input 
                                    type="color" 
                                    value={block.bgColor || '#ffffff'}
                                    onChange={(e) => { const newCanvas = [...canvasBlocks]; newCanvas[cIdx] = {...newCanvas[cIdx], bgColor: e.target.value}; setCanvasBlocks(newCanvas); }}
                                    className="w-6 h-6 rounded cursor-pointer"
                                    title="背景颜色"
                                  />
                                </div>
                              )}
                              
                              {block.type === 'heading' && <input type="text" value={block.content || ''} className="w-full border border-gray-200 rounded px-2 py-1" style={{ fontWeight: block.bold ? 'bold' : 'normal', fontStyle: block.italic ? 'italic' : 'normal', textDecoration: block.underline ? 'underline' : 'none', fontSize: (block.fontSize || 14) + 'px', textAlign: block.textAlign || 'left', color: block.color || '#000000', backgroundColor: block.bgColor || '#ffffff' }} onChange={(e) => { const newCanvas = [...canvasBlocks]; newCanvas[cIdx] = {...newCanvas[cIdx], content: e.target.value}; setCanvasBlocks(newCanvas); }} />}
                              {block.type === 'text' && <textarea value={block.content || ''} rows={4} className="w-full border border-gray-200 rounded px-2 py-1" style={{ fontWeight: block.bold ? 'bold' : 'normal', fontStyle: block.italic ? 'italic' : 'normal', textDecoration: block.underline ? 'underline' : 'none', fontSize: (block.fontSize || 12) + 'px', textAlign: block.textAlign || 'left', color: block.color || '#000000', backgroundColor: block.bgColor || '#ffffff' }} onChange={(e) => { const newCanvas = [...canvasBlocks]; newCanvas[cIdx] = {...newCanvas[cIdx], content: e.target.value}; setCanvasBlocks(newCanvas); }} />}
                              {block.type === 'table' && block.data && (
                                <div className="overflow-x-auto">
                                  <table className="min-w-full text-xs border border-gray-300">
                                    <tbody>
                                      {block.data.map((row, rIdx) => (
                                        <tr key={rIdx} className={rIdx === 0 ? "bg-gray-100" : ""}>
                                          {row.map((cell, cellIdx) => (
                                            <td key={cellIdx} className="px-2 py-1 border border-gray-200">
                                              <input 
                                                type="text" 
                                                value={cell} 
                                                className="w-full bg-transparent border-none text-xs focus:outline-none" 
                                                onChange={(e) => { 
                                                  const newCanvas = [...canvasBlocks]; 
                                                  newCanvas[cIdx].data = [...(newCanvas[cIdx].data || [])];
                                                  newCanvas[cIdx].data![rIdx] = [...(newCanvas[cIdx].data![rIdx] || [])];
                                                  newCanvas[cIdx].data![rIdx][cellIdx] = e.target.value; 
                                                  setCanvasBlocks(newCanvas); 
                                                }} 
                                              />
                                            </td>
                                          ))}
                                        </tr>
                                      ))}
                                    </tbody>
                                  </table>
                                </div>
                              )}
                              {(block.type === 'image' || block.type === 'curve') && block.src && (
                                <div>
                                  <img src={block.src} alt={block.title} className="max-w-full h-auto rounded" style={{maxHeight: '200px'}} />
                                  <input 
                                    type="text" 
                                    placeholder={block.type === 'curve' ? "添加曲线注释..." : "添加图片注释..."}
                                    value={block.caption || ''}
                                    onChange={(e) => {
                                      const newCanvas = [...canvasBlocks];
                                      newCanvas[cIdx].caption = e.target.value;
                                      setCanvasBlocks(newCanvas);
                                    }}
                                    className="w-full mt-1 text-xs text-gray-500 bg-transparent border-b border-dashed border-gray-300 focus:border-indigo-500 focus:outline-none placeholder-gray-300"
                                  />
                                </div>
                              )}
                              {block.type === 'imageGrid' && (
                                <div className="grid grid-cols-2 gap-2">
                                  {(block.images || []).map((img, imgIdx) => (
                                    <div key={imgIdx} className="relative border rounded p-1">
                                      <img src={img.src} alt={img.title} className="w-full h-auto rounded" />
                                      <button 
                                        onClick={() => {
                                          let newCanvas = [...canvasBlocks];
                                          newCanvas[cIdx].images = (newCanvas[cIdx].images || []).filter((_, i) => i !== imgIdx);
                                          setCanvasBlocks(newCanvas);
                                        }}
                                        className="absolute top-1 right-1 bg-red-500 text-white rounded-full p-1 hover:bg-red-600"
                                      >
                                        <svg className="w-3 h-3" fill="none" stroke="currentColor" viewBox="0 0 24 24"><path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2} d="M6 18L18 6M6 6l12 12" /></svg>
                                      </button>
                                    </div>
                                  ))}
                                  <label className="border-2 border-dashed border-gray-300 rounded flex items-center justify-center cursor-pointer hover:border-indigo-400 min-h-[100px]">
                                    <span className="text-gray-400 text-xs">+ 添加图片</span>
                                    <input 
                                      type="file" 
                                      className="hidden" 
                                      accept="image/*"
                                      onChange={async (e) => {
                                        const file = e.target.files?.[0];
                                        if (!file) return;
                                        const reader = new FileReader();
                                        reader.onload = () => {
                                          let newCanvas = [...canvasBlocks];
                                          if (!newCanvas[cIdx].images) newCanvas[cIdx].images = [];
                                          newCanvas[cIdx].images = [...(newCanvas[cIdx].images || []), { src: reader.result as string, title: file.name }];
                                          setCanvasBlocks(newCanvas);
                                        };
                                        reader.readAsDataURL(file);
                                      }}
                                    />
                                  </label>
                                </div>
                              )}
                            </div>
                          ))}
                          
                          {/* Add more blocks button */}
                          <div className="mt-4 flex gap-2 flex-wrap">
                            <button 
                              onClick={() => {
                                const newBlock = { id: "canvas_" + Date.now(), type: 'text' as const, content: '' };
                                setCanvasBlocks([...canvasBlocks, newBlock]);
                              }}
                              className="px-3 py-2 border-2 border-dashed border-gray-300 text-gray-500 rounded-lg text-sm hover:border-indigo-400 hover:text-indigo-600"
                            >
                              + 文本
                            </button>
                            <button 
                              onClick={() => {
                                const newBlock = { id: "canvas_" + Date.now(), type: 'heading' as const, content: '新标题' };
                                setCanvasBlocks([...canvasBlocks, newBlock]);
                              }}
                              className="px-3 py-2 border-2 border-dashed border-gray-300 text-gray-500 rounded-lg text-sm hover:border-indigo-400 hover:text-indigo-600"
                            >
                              + 标题
                            </button>
                            <button 
                              onClick={() => {
                                const newBlock = { id: "canvas_" + Date.now(), type: 'table' as const, data: [['参数', '数值'], ['', '']] };
                                setCanvasBlocks([...canvasBlocks, newBlock]);
                              }}
                              className="px-3 py-2 border-2 border-dashed border-gray-300 text-gray-500 rounded-lg text-sm hover:border-indigo-400 hover:text-indigo-600"
                            >
                              + 表格
                            </button>
                            <label className="px-3 py-2 border-2 border-dashed border-gray-300 text-gray-500 rounded-lg text-sm hover:border-indigo-400 hover:text-indigo-600 cursor-pointer">
                              + 图片
                              <input 
                                type="file" 
                                className="hidden" 
                                accept="image/*"
                                onChange={async (e) => {
                                  const file = e.target.files?.[0];
                                  if (!file) return;
                                  const reader = new FileReader();
                                  reader.onload = () => {
                                    const newBlock = { 
                                      id: "canvas_" + Date.now(), 
                                      type: 'image' as const, 
                                      src: reader.result as string,
                                      title: file.name 
                                    };
                                    setCanvasBlocks([...canvasBlocks, newBlock]);
                                  };
                                  reader.readAsDataURL(file);
                                }}
                              />
                            </label>
                            <button 
                              onClick={() => {
                                const newBlock = { id: "canvas_" + Date.now(), type: 'imageGrid' as const, images: [] };
                                setCanvasBlocks([...canvasBlocks, newBlock]);
                              }}
                              className="px-3 py-2 border-2 border-dashed border-gray-300 text-gray-500 rounded-lg text-sm hover:border-indigo-400 hover:text-indigo-600"
                            >
                              + 图片网格
                            </button>
                          </div>
                        </div>
                      )}
                    </div>
                  </div>
                </div>
              </div>
            </div>
          </div>
        )}

        {activeTab === "categories" && (
          <div className="space-y-6">
            <h1 className="text-2xl font-black text-gray-900 uppercase">Templates</h1>
            <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-3 gap-6">
              {categories.map(cat => (
                <div key={cat.id} className="bg-white rounded-lg shadow border border-gray-200 p-6">
                  <div className="flex items-center justify-between">
                    <h3 className="text-lg font-bold text-gray-900">{cat.name}</h3>
                    <span className="text-xs text-gray-500">ID: {cat.id}</span>
                  </div>
                  <p className="text-xs text-gray-500 mt-2">{cat.schema_def?.type || 'No schema'}</p>
                </div>
              ))}
              <div className="bg-white rounded-lg shadow border-2 border-dashed border-gray-300 p-6 flex flex-col items-center justify-center">
                <p className="text-sm font-medium text-gray-500 mb-4">Add New Template</p>
                <form onSubmit={handleCreateCategory} className="flex gap-2">
                  <Input value={newCatName} onChange={e => setNewCatName(e.target.value)} placeholder="Template name" className="w-32" />
                  <Button type="submit" size="sm"><Plus className="h-4 w-4" /></Button>
                </form>
              </div>
            </div>
          </div>
        )}

        {activeTab === "settings" && (
          <div className="space-y-6">
            <h1 className="text-2xl font-black text-gray-900 uppercase">Brand Settings</h1>
            <div className="bg-white rounded-lg shadow border border-gray-200 p-6 max-w-2xl">
              <form onSubmit={handleUpdateCompany} className="space-y-4">
                <div>
                  <label className="block text-xs font-medium text-gray-700 mb-1">Company Name</label>
                  <Input value={companyInfo.company_name} onChange={e => setCompanyInfo({...companyInfo, company_name: e.target.value})} />
                </div>
                <div>
                  <label className="block text-xs font-medium text-gray-700 mb-1">Contact Email</label>
                  <Input value={companyInfo.contact_email} onChange={e => setCompanyInfo({...companyInfo, contact_email: e.target.value})} />
                </div>
                <div>
                  <label className="block text-xs font-medium text-gray-700 mb-1">Website</label>
                  <Input value={companyInfo.website} onChange={e => setCompanyInfo({...companyInfo, website: e.target.value})} />
                </div>
                <div>
                  <label className="block text-xs font-medium text-gray-700 mb-1">Address</label>
                  <Input value={companyInfo.address} onChange={e => setCompanyInfo({...companyInfo, address: e.target.value})} />
                </div>
                <Button type="submit"><Save className="h-4 w-4 mr-2" /> Save</Button>
              </form>
            </div>
          </div>
        )}
      </main>

      <footer className="mt-20 border-t border-gray-100 py-20 bg-white">
        <div className="flex flex-col items-center space-y-8">
          <Layers className="h-12 w-12 text-indigo-100" />
          <p className="text-gray-300 text-[10px] font-black uppercase tracking-[1.5em]">PLM PRO SYSTEMS &copy; 2026. Data Engineering.</p>
        </div>
      </footer>
    </div>
  );
}

export default App;