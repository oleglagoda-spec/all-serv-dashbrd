type Props = {
  title: string;
  subtitle: string;
};

export default function PlatformPageHeader({ title, subtitle }: Props) {
  return (
    <header>
      <h1 className="text-2xl font-semibold text-textMain md:text-3xl">{title}</h1>
      <p className="mt-2 text-sm text-textDim">{subtitle}</p>
    </header>
  );
}
