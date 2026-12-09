import ParameterEditor, { type CategoryEditorProps } from "../components/ParameterEditor";
import FixtureEditor from "../fixtures/FixtureEditor";

export default function LampsCategory(props: CategoryEditorProps) {
  return (
    <>
      <FixtureEditor parameters={props.parameters} onChange={props.onChange} />
      <ParameterEditor {...props} />
    </>
  );
}
