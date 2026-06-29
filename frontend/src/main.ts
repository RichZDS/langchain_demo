import { createApp } from "vue";
import {
  Button,
  Collapse,
  Form,
  Input,
  Select,
  Slider,
  Spin,
} from "ant-design-vue";
import "ant-design-vue/dist/reset.css";

import App from "./App.vue";
import "./styles.css";

createApp(App)
  .use(Button)
  .use(Collapse)
  .use(Form)
  .use(Input)
  .use(Select)
  .use(Slider)
  .use(Spin)
  .mount("#app");
