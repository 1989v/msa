import { Component, type ReactNode } from 'react';
export default class GuideMapBoundary extends Component<{ children: ReactNode; en: boolean }, { failed: boolean }> {
  state = { failed: false };
  static getDerivedStateFromError() { return { failed: true }; }
  render() {
    return this.state.failed ? <p role="status">{this.props.en ? 'The 3D map is unavailable. You can still read the guides and choose a place below.' : '3D 지도를 열 수 없습니다. 아래에서 장소를 골라 해설을 읽을 수 있습니다.'}</p> : this.props.children;
  }
}
