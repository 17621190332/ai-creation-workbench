import { Image } from "lucide-react";

export default function ImageCreationPage() {
  return (
    <div className="flex h-64 items-center justify-center rounded-xl border border-dashed border-border">
      <div className="text-center">
        <Image className="mx-auto h-12 w-12 text-muted-foreground/50" />
        <h2 className="mt-4 text-lg font-semibold">图像生成</h2>
        <p className="mt-1 text-sm text-muted-foreground">此功能即将上线</p>
      </div>
    </div>
  );
}
